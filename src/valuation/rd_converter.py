import streamlit as st
import numpy as np
class RDConverter:

    def capitalize_rd(
        self,
        rd_expenses,
        amortization_years
    ):
        nonzero_year = np.count_nonzero(rd_expenses)
        if amortization_years>nonzero_year: 
            amortization_years = nonzero_year-1
        
        rd_expenses = rd_expenses.iloc[0:amortization_years+1]
        asset_value = 0
        rd_expenses = list(rd_expenses)
        #st.table(rd_expenses)

        for i, expense in enumerate(rd_expenses):

            remaining_life = (amortization_years - i) / amortization_years

            asset_value += expense * remaining_life

            #st.metric(label="RD", value=asset_value)

        return asset_value
    
    def amortize_rd(
        self,
        rd_expenses,
        amortization_years
    ):

        amort = 0
        rd_expenses = list(rd_expenses)

        for i, expense in enumerate(rd_expenses):

            if i > 0 and expense>0:
                amort += expense / amortization_years

                #st.metric(label="Amort", value=amortization_years)
        return amort