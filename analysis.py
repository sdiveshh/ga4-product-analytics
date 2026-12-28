import os
import sys

import matplotlib.pyplot as plt
import pandas as pd
import seaborn as sns
from google.cloud import bigquery
from scipy import stats

steps = ["viewed", "added_to_cart", "began_checkout", "purchased"]


def run_query(client, file_name):
    with open("sql/" + file_name) as f:
        query = f.read()
    return client.query(query).to_dataframe()


def funnel_report(data, column):
    table = data.groupby(column)[steps].sum()
    table["view_to_cart_%"] = table["added_to_cart"] / table["viewed"] * 100
    table["cart_to_checkout_%"] = table["began_checkout"] / table["added_to_cart"] * 100
    table["checkout_to_buy_%"] = table["purchased"] / table["began_checkout"] * 100
    table["overall_%"] = table["purchased"] / table["viewed"] * 100
    table = table.round(2)
    table.to_csv("outputs/funnel_" + column + ".csv")
    print(table)


def retention_report(data):
    data["cohort_week"] = pd.to_datetime(data["cohort_week"])
    data["activity_week"] = pd.to_datetime(data["activity_week"])
    data["week_number"] = (data["activity_week"] - data["cohort_week"]).dt.days // 7

    users = data.pivot_table(index="cohort_week", columns="week_number",
                             values="user_pseudo_id", aggfunc="nunique")
    retention = users.div(users[0], axis=0) * 100

    # empty cell: either nobody came back (0) or that week is not in the data yet (blank)
    retention = retention.fillna(0)
    last_week = data["activity_week"].max()
    for cohort in retention.index:
        for week in retention.columns:
            if cohort + pd.Timedelta(weeks=week) > last_week:
                retention.loc[cohort, week] = None

    retention.index = retention.index.strftime("%d %b")
    retention.round(2).to_csv("outputs/retention.csv")

    plot_data = retention.drop(columns=0).dropna(how="all")
    plt.figure(figsize=(11.9, 5.35))
    sns.heatmap(plot_data, annot=True, fmt=".1f", cmap="Blues", cbar=False,
                annot_kws={"size": 13})
    plt.title("Weekly retention (%)", fontsize=18)
    plt.xlabel("Weeks after first visit", fontsize=14)
    plt.ylabel("First visit week", fontsize=14)
    plt.xticks(fontsize=13)
    plt.yticks(fontsize=13, rotation=0)
    plt.tight_layout()
    plt.savefig("outputs/retention_heatmap.png", dpi=150)
    plt.close()


def device_test(data):
    data = data[data["device"].isin(["mobile", "desktop"])]

    # chi-square test on conversion
    counts = pd.crosstab(data["device"], data["converted"])
    chi_p = stats.chi2_contingency(counts)[1]
    conversion = data.groupby("device")["converted"].mean() * 100

    # t-test on revenue of buyers
    buyers = data[data["converted"] == 1].dropna(subset=["revenue"])
    mobile = buyers[buyers["device"] == "mobile"]["revenue"].astype(float)
    desktop = buyers[buyers["device"] == "desktop"]["revenue"].astype(float)
    t_p = stats.ttest_ind(mobile, desktop, equal_var=False).pvalue

    lines = [
        f"Mobile conversion: {conversion['mobile']:.2f}%",
        f"Desktop conversion: {conversion['desktop']:.2f}%",
        f"Chi-square p-value: {chi_p:.4f}",
        f"Mobile revenue per buyer: {mobile.mean():.2f}",
        f"Desktop revenue per buyer: {desktop.mean():.2f}",
        f"T-test p-value: {t_p:.4f}",
    ]
    report = "\n".join(lines)
    print(report)
    with open("outputs/device_test.txt", "w") as f:
        f.write(report)


def main():
    os.makedirs("outputs", exist_ok=True)
    client = bigquery.Client(project=sys.argv[1])

    funnel = run_query(client, "02_funnel.sql")
    funnel["all"] = "all"
    for column in ["all", "device", "medium"]:
        funnel_report(funnel, column)

    retention_report(run_query(client, "03_cohorts.sql"))
    device_test(run_query(client, "04_ab_users.sql"))


if __name__ == "__main__":
    main()
