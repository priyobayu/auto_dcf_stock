import pandas as pd



class CostOfCapitalCalculator:
    def __init__(self):
        
        self.beta_table = pd.read_csv("data/industry_data.csv")

    def calculate_wacc(
        self,
        equity_cost,
        debt_cost,
        equity_weight,
        debt_weight,
        tax_rate
    ):
        wacc = (
            equity_weight * equity_cost +
            debt_weight * debt_cost * (1 - tax_rate)
        )
        return wacc
    
    def calculate_equity_cost(
        self,
        risk_free_rate,
        beta,
        equity_risk_premium
    ):
        equity_cost = risk_free_rate + beta * equity_risk_premium
        return equity_cost
    
    def calculate_debt_cost(
        self,
        risk_free_rate,
        credit_spread
    ):
        debt_cost = risk_free_rate + credit_spread
        return debt_cost
    
    def get_industry_beta(

    self,

    industry
    ):  
        row = self.beta_table[
            self.beta_table["Industry Name"] == industry
        ]

        if row.empty:

            return None

        return row.iloc[0]["Unlevered Beta"]
    
    def calculate_levered_beta(
        self,
        unlevered_beta,
        debt_to_equity_ratio,
        tax_rate
    ):
        levered_beta = unlevered_beta * (1 + (1 - tax_rate) * debt_to_equity_ratio)
        return levered_beta
    
    def calculate_market_value_of_equity(
        self,
        price,
        shares_outstanding
    ):
        return price * shares_outstanding
    
    def calculate_market_value_of_debt(
        self,
        book_debt,
        debt_cost,
        risk_free_rate,
        interest_expense,
        maturity_years
    ):
        
        market_value_of_debt = interest_expense / debt_cost * (1 - (1 + debt_cost) ** -maturity_years) + book_debt / (1 + risk_free_rate) ** maturity_years
        return market_value_of_debt