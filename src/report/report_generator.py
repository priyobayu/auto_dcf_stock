import pandas as pd
import matplotlib.pyplot as plt
import streamlit as st
import altair as alt

class ReportGenerator:

    def generate_report(
            self, 
            forecast, 
            per_data, 
            metrics_data, 
            cost_of_capital,
            invested_capital, 
            value_data, 
            price,
            fx_rate
            ):
        
        #CONFIG ============================================
        st.set_page_config(
            page_title="Financial Forecast Report",
            page_icon="📊",
            layout="wide"
            )
        
        #DATA ==============================================
        years = range(0, len(forecast.revenue))
        df = pd.DataFrame({
            "Year": years,
            "Revenue": [round(x / 1e6, 0) for x in forecast.revenue],
            "EBIT": [round(x / 1e6, 0) for x in forecast.ebit],
            "Tax Rate (%)": [(1 - forecast.nopat[i]/forecast.ebit[i])*100 for i in years],
            "NOPAT": [round(x / 1e6, 0) for x in forecast.nopat],
            "Reinvestment": [round(x / 1e6, 0) for x in forecast.reinvestment],
            "FCFF": [round(x / 1e6, 0) for x in forecast.fcff]
        })

        df_per = per_data
        df_hist, df_metrics = metrics_data
        df_value = value_data

        #SHOW RESULTS ========================================
        #Prices

        # Current Condition
        
        cols = st.columns([1,0.4,1])
        top_right = cols[2].container(
            border=True, height="stretch", vertical_alignment="top"
        )

        top_center = cols[1].container(
            border=True, height="stretch", vertical_alignment="center", horizontal_alignment="center"
        )

        top_left = cols[0].container(
            border=True, height="stretch", vertical_alignment="top"
        )

        with top_left:
            st.subheader("Financial Data")
            df_hist = pd.DataFrame({
                "Revenue": df_hist["Revenue"],
                "Operating Income": df_hist["Income"]
            })

            st.bar_chart(df_hist, stack=False, height="stretch")
        
        with top_center:
            st.subheader("Key Financial Metrics")
            st.metric(
                label="Normalized EBIT",
                value=f"{df_hist["Operating Income"].iloc[0]/1000:.2f} B"
            )
            st.metric(
                label="Revenue Growth",
                value=f"{df_metrics["Revenue Growth"][0]*100:.2f} %"
            )
            
            st.metric(
                label="Operating Margin",
                value=f"{df_metrics["Operating Margin"][0]*100:.2f} %"
            )

            st.metric(
                label="Sales to Capital Ratio",
                value=f"{df_hist['Revenue'].iloc[0]*1e6/invested_capital:.2f}"
            )

            st.metric(
                label="ROIC",
                value=f"{df['NOPAT'].iloc[0]*1e6/invested_capital*100:.2f} %"
            )

            st.metric(
                label="Cost of Capital",
                value=f"{cost_of_capital*100:.2f} %"
            )

            # st.table((df_metrics.T * 100).style.format("{:.2f}%"),
            #         border=False, hide_header=True)

#======================PER Graph======================
        with top_right:
            st.subheader("Historical PER")
            # Ensure correct dtypes
            df_per["Date"] = pd.to_datetime(df_per["Date"]).dt.tz_localize(None)

            chart = alt.Chart(df_per).mark_line().encode(
                x=alt.X(
                    "Date:T",
                    axis=alt.Axis(
                        format="%b %Y",
                        tickCount={"interval": "month", "step": 1},
                        labelAngle=-45
                    )
                ),
                y="PER:Q"
            )

            st.altair_chart(chart, use_container_width=True, height="stretch")
        
        #Forecast the Future ==================================================
        cols = st.columns([2, 1, 0.7])
        bottom_left = cols[0].container(
            border=True, height="stretch", vertical_alignment="top"
        )
        
        bottom_center = cols[1].container(
            border=True, height="stretch", vertical_alignment="center"
        )

        bottom_right = cols[2].container(
            border=True, height="stretch", vertical_alignment="center"
        )
        
        with bottom_left:
            st.subheader("Forecast Table")
            st.dataframe(df.transpose())

        with bottom_center:
            st.subheader("Forecast Graph")
            st.line_chart(df.set_index("Year")[["Revenue", "EBIT", "FCFF"]], 
                          x_label="Year", y_label="Amount (in Millions)", 
                          height=400)
            
        with bottom_right:
            st.subheader("Valuation Summary")
            st.metric(
                label="PV of Free Cashflow",
                value=f"{df_value["Present Value"][0]/1e9:.0f} B"
            )
            st.metric(
                label="PV of Terminal Value",
                value=f"{df_value["Terminal Value"][0]/1e9:.0f} B"
            )
            
            st.metric(
                label="Intrinsic Value",
                value=f"{df_value["Intrinsic Value"][0]/fx_rate:.0f} USD",
            )
            delta = (df_value["Intrinsic Value"][0]/(price * fx_rate)-1)*100
            if delta > 0:
                delta_text = "(Undervalued)"
            else: delta_text = "(Overvalued)"

            st.metric(
                label="Current Price",
                value=f"{price:.0f} USD",
                delta=f"{delta:.2f}% {delta_text}"
            )

            # st.table((df_metrics.T * 100).style.format("{:.2f}%"),
            #         border=False, hide_header=True)