# Product Analytics & User Behaviour: GA4 E-commerce

Funnel, retention and group comparison on Google's public, obfuscated GA4 sample
from the Google Merchandise Store (Nov 2020 - Jan 2021).

**Stack:** BigQuery (SQL window functions), Python (pandas, SciPy, seaborn), Power BI

## Questions
1. Where do shoppers drop off between viewing and buying?
2. How many first-time visitors return in later weeks?
3. Is the mobile and desktop conversion gap more than noise?

## Funnel definitions
| Step | Meaning |
|---|---|
| Viewed | Session opened a product (`view_item`) |
| Added to cart | First add to cart came after the first view, same session |
| Began checkout | Started checkout after adding to cart |
| Purchased | Completed a purchase after starting checkout |

## Setup and run

You need Python 3.10+, a Google account and the [Google Cloud CLI](https://cloud.google.com/sdk/docs/install).

**1. Create a Google Cloud project.** Open the [BigQuery console](https://console.cloud.google.com/bigquery), create a project and copy its Project ID. The free BigQuery sandbox needs no billing account.

**2. Sign in and enable BigQuery**

    gcloud auth login
    gcloud config set project YOUR_PROJECT_ID
    gcloud services enable bigquery.googleapis.com
    gcloud auth application-default login

The last command lets the Python script use your account. No key file is needed, and none should be committed.

**3. Set up Python** (Windows PowerShell)

    git clone https://github.com/sdiveshh/ga4-product-analytics.git
    cd ga4-product-analytics
    python -m venv .venv
    .venv\Scripts\Activate.ps1
    pip install -r requirements.txt

On macOS or Linux, activate with `source .venv/bin/activate`.

**4. Run**

    python analysis.py YOUR_PROJECT_ID

Results are saved in `outputs/`.

**Google Colab instead:** upload the project, then run `from google.colab import auth; auth.authenticate_user()` followed by `%run analysis.py YOUR_PROJECT_ID`.

## Results
- 19.7% of product-view sessions added to cart, the biggest drop in the funnel.
- 34.9% of those went on to checkout, and 52.0% of checkouts ended in a purchase.
- User conversion was 7.39% on mobile and 7.01% on desktop (p = 0.084, not significant).
- Week 1 retention ranged from 2.4% to 5.7% across cohorts.

![Dashboard](dashboard.png)

![Retention](outputs/retention_heatmap.png)

## Recommendations
1. **Product page:** 80% of view sessions do not add to cart. Test a clearer add-to-cart button, price and stock information. Measure view-to-cart rate.
2. **Cart:** 65% of add-to-cart sessions do not start checkout. Test showing delivery costs in the cart. Measure cart-to-checkout rate.
3. **Return visits:** week 1 retention is under 6%. Test a reminder for opted-in users who left items in the cart. Measure week 1 retention.

## Limitations
- The funnel uses the first time each step happens in a session, and skips out-of-order steps
- Device test covers mobile and desktop only (tablet excluded)
- The dashboard medium chart hides `(data deleted)` and `<Other>`
- Obfuscated sample data; some values are placeholders
- `medium` is the user's first acquisition medium, not the session's
- Mobile vs desktop is observational, not an experiment
- Three months only; later cohorts have fewer observed weeks
