// Power Query (M) — cleaning/typing pattern used for each CSV table.
// In Power BI Desktop: Transform data > Advanced Editor, paste per query and
// change the file name / column types. The PBIP semantic model already
// contains equivalent partitions driven by the pDataFolder parameter.
let
    Source = Csv.Document(File.Contents(pDataFolder & "\claims.csv"),
        [Delimiter=",", Encoding=65001, QuoteStyle=QuoteStyle.None]),
    Promoted = Table.PromoteHeaders(Source, [PromoteAllScalars=true]),
    Typed = Table.TransformColumnTypes(Promoted, {
        {"claim_id", type text}, {"member_id", type text}, {"provider_id", type text},
        {"claimed_amount", type number}, {"approved_amount", type number}, {"paid_amount", type number},
        {"submission_date", type date}, {"settlement_date", type date},
        {"length_of_stay_days", Int64.Type}, {"emergency_flag", Int64.Type}, {"fraud_flag", Int64.Type}}),
    Trimmed = Table.TransformColumns(Typed, {}, each if _ is text then Text.Trim(_) else _),
    Deduped = Table.Distinct(Trimmed, {"claim_id"}),
    WithSettlementDays = Table.AddColumn(Deduped, "settlement_days",
        each if [settlement_date] = null or [submission_date] = null then null
             else Duration.Days([settlement_date] - [submission_date]), Int64.Type),
    FilteredErrors = Table.RemoveRowsWithErrors(WithSettlementDays)
in
    FilteredErrors
