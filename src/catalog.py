DATA_NOTES = (
    "Source: UCI Online Retail II, a UK online gift-ware retailer, "
    "2009-12-01 to 2011-12-09. All money is in GBP. "
    "The data snapshot date is 2011-12-09: treat that as 'today'. "
    "Never use CURRENT_DATE or NOW()."
)

CATALOG = {
    "customer_risk": {
        "description": (
            "Only the customers flagged as at risk of churning, NOT all customers. "
            "Flag rule: at least 3 order days, overdue_ratio > 3, and last order "
            "at most 180 days before 2011-12-09. One row per flagged customer."
        ),
        "columns": {
            "customer_id": "Customer id, text.",
            "n_orders": "Number of distinct order days (same-day invoices count once).",
            "median_gap": "Median number of days between this customer's consecutive order days.",
            "days_since_last": "Days from the last order to 2011-12-09.",
            "overdue_ratio": "days_since_last divided by median_gap, rounded to 1 decimal. "
                             "Above 1 means later than their usual rhythm.",
            "value_at_risk_90d": "Estimated GBP spend over 90 days at the customer's own "
                                 "historical rate (total spend / max(days between first and "
                                 "last order, 90) * 90), rounded to whole pounds. An estimate, not a forecast.",
        },
    },
    "customer_metrics": {
        "description": (
            "One row per identified customer (all customers, flagged or not). "
            "Use this to count customers or compare a customer with others."
        ),
        "columns": {
            "customer_id": "Customer id, text.",
            "n_orders": "Number of distinct order days.",
            "last_order_date": "Date of the most recent order.",
            "median_gap": "Median days between consecutive order days. NULL if only one order.",
            "avg_order_value": "Average GBP value per order day.",
            "days_since_last": "Days from last_order_date to 2011-12-09.",
            "overdue_ratio": "days_since_last / median_gap. NULL if only one order.",
        },
    },
    "orders": {
        "description": (
            "One row per identified customer per calendar day. "
            "Invoices placed by the same customer on the same day are merged."
        ),
        "columns": {
            "customer_id": "Customer id, text.",
            "order_date": "Calendar date of the order.",
            "n_invoices": "Number of distinct invoices that day.",
            "order_value": "Total GBP value of that day's orders.",
        },
    },
    "sales_all": {
        "description": (
            "One row per invoice line, about a million rows. Excludes cancelled "
            "invoices (invoice starting with C), adjustments (starting with A), and "
            "lines with quantity or price <= 0, so totals are sales before returns. "
            "customer_id can be NULL (guest purchases)."
        ),
        "columns": {
            "invoice": "Invoice number, text.",
            "stock_code": "Product code, text.",
            "description": "Product name, text.",
            "quantity": "Units sold on this line.",
            "invoice_date": "Date and time of the invoice.",
            "price": "Unit price in GBP.",
            "customer_id": "Customer id, text. NULL for guest purchases.",
            "country": "Country of the customer.",
            "line_total": "quantity * price in GBP.",
        },
    },
}