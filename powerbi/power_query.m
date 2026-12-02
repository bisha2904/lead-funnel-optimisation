// Create a text parameter named DataFolder first, e.g. C:\repos\lead-funnel-optimisation\data\raw\
// Then create one Blank Query per block below and paste it into Advanced Editor.

// ---- Query: Leads
let
  Source = Csv.Document(File.Contents(DataFolder & "leads.csv"), [Delimiter=",", Encoding=65001]),
  Headers = Table.PromoteHeaders(Source),
  Typed = Table.TransformColumnTypes(Headers, {
    {"lead_id", type text}, {"created_date", type date}, {"source", type text}, {"region", type text},
    {"industry", type text}, {"company_size", type text}, {"rep_id", type text}, {"lead_score", Int64.Type},
    {"first_response_hours", type number}, {"is_mql", Int64.Type}, {"is_sql", Int64.Type},
    {"is_opportunity", Int64.Type}, {"is_won", Int64.Type}, {"mql_date", type date}, {"sql_date", type date},
    {"opportunity_date", type date}, {"close_date", type date}, {"highest_stage", type text},
    {"lost_reason", type text}, {"deal_value_inr", Int64.Type}}, "en-US"),
  Band = Table.AddColumn(Typed, "response_band", each
    if [first_response_hours] <= 1 then "1) 0-1h" else if [first_response_hours] <= 4 then "2) 1-4h"
    else if [first_response_hours] <= 24 then "3) 4-24h" else "4) >24h", type text)
in Band

// ---- Query: Spend
let
  Source = Csv.Document(File.Contents(DataFolder & "marketing_spend.csv"), [Delimiter=",", Encoding=65001]),
  Typed = Table.TransformColumnTypes(Table.PromoteHeaders(Source),
    {{"month", type date}, {"source", type text}, {"spend_inr", Int64.Type}}, "en-US")
in Typed

// ---- Query: Reps
let
  Source = Csv.Document(File.Contents(DataFolder & "sales_reps.csv"), [Delimiter=",", Encoding=65001]),
  Headers = Table.PromoteHeaders(Source)
in Headers
