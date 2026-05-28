import pandas as pd
import streamlit as st


class PERCalculator:

    def calculate_historical_per(

        self,

        price_history,
        net_income_history,
        net_income_ttm,
        shares_outstanding

    ):

        eps_history = (
            net_income_history
            / shares_outstanding
        )

        eps_ttm = (
            net_income_ttm
            / shares_outstanding
        )

        #st.table(eps_history)
        #st.metric(label="s",value=eps_ttm)

        per_data = []
        #st.line_chart(price_history["Close"])

        # ==================================
        # Historical yearly PER
        # ==================================

        for date, eps in eps_history.items():

            if eps <= 0:
                continue

            prices = price_history[

                price_history.index.year
                == date.year

            ]["Close"]

            per_data.append(

                pd.DataFrame({

                    "Date": prices.index,

                    "PER": prices / eps
                })
            )

        # ==================================
        # Current year TTM PER
        # ==================================

        current_year = (
            pd.Timestamp.now().year
        )

        prices_ttm = price_history[

            price_history.index.year
            == current_year

        ]["Close"]

        per_data.append(

            pd.DataFrame({

                "Date": prices_ttm.index,

                "PER": prices_ttm / eps_ttm
            })
        )

        return pd.concat(

            per_data,

            ignore_index=True
        )