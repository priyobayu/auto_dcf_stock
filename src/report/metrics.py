import pandas as pd


class FinancialMetrics:

    def financial_metrics(self, historical_data, ttm_data, rd_amortization, ttl10k):

        revenue_hist = historical_data.revenue
        income_hist = historical_data.operating_income
        revenue_ttm = ttm_data.revenue
        income_ttm = ttm_data.operating_income

        rd_expense = ttm_data.rd_expenses

        income_ttm_normalized = income_ttm + rd_expense - rd_amortization

        revenue_hist.index = revenue_hist.index.year
        income_hist.index = income_hist.index.year

        df_hist = pd.DataFrame({
            "Revenue": revenue_hist / 1e6,
            "Income": income_hist/1e6
        })

        ttm_year = (
            pd.Timestamp.now().year
        )

        df_ttm = pd.DataFrame({
            "Revenue": [revenue_ttm/1e6],
            "Income": [income_ttm_normalized/1e6],
        },
        index=[ttm_year])

        df_hist = pd.concat([df_ttm, df_hist])

        rev_growth = (df_hist.iloc[0].Revenue/df_hist.iloc[1].Revenue - 1)/ttl10k

        df_metrics = pd.DataFrame({
            "Revenue Growth": [rev_growth],
            "Operating Margin": [income_ttm_normalized/revenue_ttm]
        })

        return df_hist, df_metrics