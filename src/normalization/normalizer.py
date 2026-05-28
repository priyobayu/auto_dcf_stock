from src.models.financial_data import FinancialData


class FinancialNormalizer:

    def normalize(self, raw_data, period="annual", output="latest"):
        
        info = raw_data["info"]

        if period == "annual":
            income = raw_data["income_statement"]
            balance = raw_data["balance_sheet"]
        
        elif period == "quarterly":
            income = raw_data["quarterly_income_statement"]
            balance = raw_data["quarterly_balance_sheet"]

        revenue = self.safe_extract(
            income,
            [
                "Total Revenue",
                "Operating Revenue"
            ],
            output=output,
            ttm_method="sum"
        )

        operating_income = self.safe_extract(
            income,
            [
                "EBIT"
            ],
            output=output,
            ttm_method="sum"
        )
        net_income = self.safe_extract(
            income,
            [
                "Net Income",
                "Net Income Common Stockholders",
                "Net Income Including Noncontrolling Interests",
                "Net Income Continuous Operations"
            ],
            output=output,
            ttm_method="sum"
        )

        cash = self.safe_extract(
            balance,
            [
                "Cash And Cash Equivalents",
                "Cash"
            ],
            output=output
        )

        interest_expense = self.safe_extract(
            income,
            [
                "Interest Expense"
            ],
            output=output,
            ttm_method="sum"
        )

        pretax_income = self.safe_extract(
            income,
            [
                "Pretax Income"
            ],
            output=output,
            ttm_method="sum"
        )
        
        tax_provision = self.safe_extract(
            income,
            [
                "Tax Provision"
            ],
            output=output,
            ttm_method="sum"
        )
        
        book_equity = self.safe_extract(
            balance,
            [
                "Common Stock Equity"
            ],
            output=output
        )
       
        book_debt = self.safe_extract(
            balance,
            [
                "Total Debt"
            ],
            output=output
        )

        rd_expenses = self.safe_extract(
            income,
            [
                "Research & Development",
                "Research And Development",
                "R&D"
            ],
            output=output,
            ttm_method="sum"
        )

        price_history = raw_data["price_history"]

        shares = info.get("sharesOutstanding")
        price = info.get("currentPrice")

        return FinancialData(
            revenue=revenue,
            operating_income=operating_income,
            net_income=net_income,
            cash=cash,
            shares_outstanding=shares,
            interest_expense = interest_expense,
            pretax_income = pretax_income,
            tax_provision = tax_provision,
            book_equity = book_equity,
            book_debt = book_debt,
            rd_expenses = rd_expenses,
            price = price,
            price_history = price_history
        )

    def safe_extract(
        self,
        dataframe,
        possible_names,
        output="latest",
        ttm_method = "latest"
    ):

        for name in possible_names:

            if name in dataframe.index:

                data = dataframe.loc[name]

                if output == "latest":
                    return data.iloc[0]

                elif output == "historical":
                    return data

                elif output == "ttm":
                    if ttm_method == "sum":
                        return data.iloc[:4].sum()
                    elif ttm_method == "latest":
                        return data.iloc[0]

        return None