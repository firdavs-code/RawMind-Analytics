# Power BI — DAX Measures Reference

Measures I use across most sales/analytics dashboards.
Paste these into your Power BI model's measure table.

---

## Revenue Measures

```dax
Total Revenue =
SUMX(
    Orders,
    Orders[Quantity] * Orders[Unit Price]
)

Revenue LY =
CALCULATE(
    [Total Revenue],
    SAMEPERIODLASTYEAR('Date'[Date])
)

Revenue YoY % =
DIVIDE(
    [Total Revenue] - [Revenue LY],
    [Revenue LY],
    BLANK()
)

Revenue MTD =
CALCULATE(
    [Total Revenue],
    DATESMTD('Date'[Date])
)

Revenue YTD =
CALCULATE(
    [Total Revenue],
    DATESYTD('Date'[Date])
)
```

---

## Order Metrics

```dax
Total Orders =
DISTINCTCOUNT(Orders[Order ID])

Avg Order Value =
DIVIDE(
    [Total Revenue],
    [Total Orders],
    0
)

Orders per Customer =
DIVIDE(
    [Total Orders],
    DISTINCTCOUNT(Orders[Customer ID]),
    0
)
```

---

## Customer Metrics

```dax
Active Customers =
CALCULATE(
    DISTINCTCOUNT(Orders[Customer ID]),
    DATESINPERIOD(
        'Date'[Date],
        LASTDATE('Date'[Date]),
        -90,
        DAY
    )
)

New Customers =
CALCULATE(
    DISTINCTCOUNT(Orders[Customer ID]),
    FILTER(
        Customers,
        Customers[First Order Date] >= MIN('Date'[Date])
            && Customers[First Order Date] <= MAX('Date'[Date])
    )
)

Customer Retention Rate =
VAR PrevPeriodCustomers =
    CALCULATE(
        DISTINCTCOUNT(Orders[Customer ID]),
        DATEADD('Date'[Date], -1, MONTH)
    )
VAR RetainedCustomers =
    CALCULATE(
        DISTINCTCOUNT(Orders[Customer ID]),
        INTERSECT(
            VALUES(Orders[Customer ID]),
            CALCULATETABLE(
                VALUES(Orders[Customer ID]),
                DATEADD('Date'[Date], -1, MONTH)
            )
        )
    )
RETURN
    DIVIDE(RetainedCustomers, PrevPeriodCustomers, BLANK())
```

---

## Running Totals & Rolling Averages

```dax
Running Total Revenue =
CALCULATE(
    [Total Revenue],
    FILTER(
        ALL('Date'),
        'Date'[Date] <= MAX('Date'[Date])
    )
)

Rolling 30D Revenue =
CALCULATE(
    [Total Revenue],
    DATESINPERIOD(
        'Date'[Date],
        LASTDATE('Date'[Date]),
        -30,
        DAY
    )
)
```

---

## Formatting Helpers

```dax
Revenue Display =
SWITCH(
    TRUE(),
    [Total Revenue] >= 1000000, FORMAT([Total Revenue] / 1000000, "0.0") & "M",
    [Total Revenue] >= 1000,    FORMAT([Total Revenue] / 1000, "0.0") & "K",
    FORMAT([Total Revenue], "#,##0")
)
```

---

## Notes

- Always create a dedicated `_Measures` table to keep the model clean.
- Mark your `Date` table as a Date Table in Power BI for time intelligence to work.
- Use `DIVIDE()` instead of `/` to handle division by zero gracefully.
