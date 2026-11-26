#!/usr/bin/env bash
# Download the official source files into data/raw/.
set -euo pipefail
cd "$(dirname "$0")/../data/raw"
curl -sSLf -o autumn2026.xlsx "https://assets.publishing.service.gov.uk/media/6b00617707e86cba56db9779/Benefit-Expenditure-and-Caseloads-Tables-Autumn-2026..xlsx"
curl -sSLf -o obr_pfd_oct2026.xlsx "https://obr.uk/download/public-finances-databank-october-2026-efo/"
curl -sSLf -o obr_wtr_oct2024_charts.xlsx "https://obr.uk/download/welfare-trends-report-october-2024-charts-and-tables/"
curl -sSLf -o obr_wtr_jan2019_charts.xlsx "https://obr.uk/download/january-2019-welfare-trends-report-charts-tables/"
ls -l
