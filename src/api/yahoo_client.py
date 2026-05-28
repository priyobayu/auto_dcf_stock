import yfinance as yf


class YahooClient:

    def get_financial_data(self, ticker_symbol):

        ticker = yf.Ticker(ticker_symbol)

        data = {

            # Annual
            "income_statement": ticker.financials,
            "balance_sheet": ticker.balance_sheet,
            "cash_flow": ticker.cashflow,

            # Quarterly
            "quarterly_income_statement":
                ticker.quarterly_financials,

            "quarterly_balance_sheet":
                ticker.quarterly_balance_sheet,

            "quarterly_cash_flow":
                ticker.quarterly_cashflow,

            # Other
            "info": ticker.info,

            "price_history": ticker.history(period="10y")
        }

        return data
    
    def get_fx_rate(self, from_currency, to_currency):

        fx_ticker = (
            f"{from_currency}"
            f"{to_currency}=X"
        )

        fx = yf.Ticker(fx_ticker)

        fx_rate = fx.history(period="1d")["Close"].iloc[0]

        return fx_rate