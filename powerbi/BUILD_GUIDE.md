# Power BI build guide

This folder is a **build kit**, not a finished `.pbix`. Allow about 30-45 minutes in Power BI Desktop.

## 1. Load data
1. Transform data > Manage Parameters > New: `DataFolder` (Text) = full path to `data/raw/`, ending with a slash.
2. Create the queries `Leads`, `Spend`, `Reps` from `power_query.m`, then Close & Apply.
3. Turn off Options > Data Load > Auto date/time.

## 2. Model
Create the calculated tables and measures in `measures.dax`. Mark `Date` as a date table.
Sort `Date[Month]` by `MonthSort`, and `Stage[Stage]` by `StageOrder`.

| From (one) | To (many) | Filter |
|---|---|---|
| Date[Date] | Leads[created_date] | single |
| Date[Date] | Spend[month] | single |
| Source[source] | Leads[source] | single |
| Source[source] | Spend[source] | single |
| Reps[rep_id] | Leads[rep_id] | single |

`Stage` stays disconnected. Spend is monthly by source, so slice spend visuals only by Date (month) and Source,
never by region, size or rep.

## 3. Theme
View > Themes > Browse > `theme.json`.

## 4. Pages
| Page | Visuals |
|---|---|
| Overview | Cards: Total Leads, Won Deals, Win Rate %, Revenue. Funnel: Stage[Stage] x Funnel Count. Line: Month x Revenue |
| Channels | Bar: Source x Revenue to Spend. Bar: Source x Win Rate %. Table: Leads, Spend, Cost per Win, Revenue |
| Sales response | Column: response_band x MQL to SQL %. Matrix: rep x Median Response Hours, MQL to SQL % |
| Losses & segments | Stacked bar: highest_stage x lost_reason (filter is_won = 0). Matrix: company_size x region x Win Rate % |

Slicers: Date[Month], Source[source] on all pages; region and company_size only on non-spend pages.

## 5. Check your totals (no filters)
Leads 12,000 | MQLs 5,483 | SQLs 2,681 | Opportunities 1,637 | Won 430 | Revenue 97,468,000 | Spend 12,161,600
