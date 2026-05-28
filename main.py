import pandas as pd
import streamlit as st
from src.api.yahoo_client import YahooClient

from src.normalization.normalizer import (
    FinancialNormalizer
)

from src.models.assumptions import (
    Assumptions
)

from src.valuation.rd_converter import (
    RDConverter
)

from src.valuation.cost_of_capital import (
    CostOfCapitalCalculator
)

from src.valuation.forecast_engine import (
    ForecastEngine
)

from src.valuation.dcf_engine import (
    DCFValuationEngine
)

from src.report.report_generator import (
    ReportGenerator
)

from src.valuation.per_calculator import (
    PERCalculator
)

from src.report.metrics import (
    FinancialMetrics
)


def main():
    cols = st.columns(2)
    with cols[0]:
        ticker = st.text_input(
                "Ticker",
                value="ADBE"
            )
    with cols[1].container(height="stretch",vertical_alignment="bottom"):
        analyze = st.button(
        "Analyze"
        )
    

    #ticker = "ADBE"
    #===============================================
    # Fetch and Normalize Financial Data
    #===============================================

    client = YahooClient()
    
    raw_data = client.get_financial_data(ticker)


    normalizer = FinancialNormalizer()
    latest_data = normalizer.normalize(raw_data,period="annual",output="latest")
    historical_data = normalizer.normalize(raw_data,period="annual",output="historical")
    ttm_data = normalizer.normalize(raw_data,period="quarterly",output="ttm")
    #period options: "annual", "quarterly"
    #output options: "latest", "historical", "ttm"
    #print(historical_data.net_income)
    cols = st.columns([0.2,0.3,2])
    price_currency = raw_data["info"]["currency"]
    with cols[0]:
        st.write(f"Price in {price_currency}")
    fin_currency = raw_data["info"]["financialCurrency"]
    with cols[1]:
        st.write(f"Financials in {fin_currency}")

    if price_currency != fin_currency:
        fx_rate = client.get_fx_rate(price_currency, fin_currency)
        with cols[2]:
            st.write(f"FX Rate ({price_currency} to {fin_currency}): {fx_rate:.4f}")
    else:
        fx_rate = 1.0

    #===============================================
    # Set Assumptions
    #===============================================
    st.sidebar.header(
    "Forecast Assumptions"
    )
    rev_growth_rate = st.sidebar.number_input(
        "Revenue Growth Rate (%)",
        value=12
        )
    operating_margin = st.sidebar.number_input(
        "Operating Margin (%)",
        value=40
    )
    tax_rate = st.sidebar.number_input(
        "Marginal Tax (%)",
        value=25
    )
    cagr = st.sidebar.number_input(
        "CAGR (%)",
        value=5
    )
    risk_free = st.sidebar.number_input(
        "Risk Free Rate (%)",
        value=4.43
    )
    s2c_init = st.sidebar.number_input(
        "Sales to Capital Ratio (Initial)",
        value=1.52
    )
    s2c_final = st.sidebar.number_input(
        "Sales to Capital Ratio (Final)",
        value=1.52
    )
    assumptions = Assumptions(
        country="USA",
        industry="Software (System & Application)",
        revenue_growth_rate=rev_growth_rate/100,
        operating_margin=operating_margin/100,
        cagr=cagr/100,
        target_operating_margin=operating_margin/100,
        tax_rate=tax_rate/100,
        terminal_growth_rate=risk_free/100,
        forecast_years=10,
        sales_to_capital_ratio_init=s2c_init,
        sales_to_capital_ratio_final=s2c_final,
        risk_free_rate=risk_free/100
    )


    #===============================================
    # R&D Capitalization
    #===============================================
    rd_converter = RDConverter()
    if historical_data.rd_expenses is not None and historical_data.rd_expenses.sum() > 0:
        st.sidebar.subheader("R&D Capitalization")
        amortization_years = st.sidebar.number_input(
            "R&D Amortization Period (Years)",
            value=3
        )
        rd_asset_value = rd_converter.capitalize_rd(
            historical_data.rd_expenses,
            amortization_years=amortization_years
        )
        rd_amortization = rd_converter.amortize_rd(
            historical_data.rd_expenses,
            amortization_years=amortization_years
        )
    else:
        st.write("No R&D expenses found in historical data.")
        rd_asset_value = 0
        rd_amortization = 0
        return 0

    #===============================================
    # Cost of Capital Calculation
    #===============================================
    cost_of_capital_calculator = CostOfCapitalCalculator()
    unlev_beta = cost_of_capital_calculator.get_industry_beta(
        assumptions.industry
    )
    print(f"Unlevered Beta for {assumptions.industry}: {unlev_beta}")

    calculated_debt_cost = cost_of_capital_calculator.calculate_debt_cost(
        risk_free_rate=assumptions.risk_free_rate,
        credit_spread=0.007
    )

    print(f"Calculated Debt Cost: {calculated_debt_cost:.2%}")
    
    market_debt = cost_of_capital_calculator.calculate_market_value_of_debt(
        book_debt=latest_data.book_debt,
        debt_cost=calculated_debt_cost,
        risk_free_rate=assumptions.risk_free_rate,
        interest_expense=ttm_data.interest_expense,
        maturity_years=5
    )

    print(f"Book Value of Debt: {ttm_data.book_debt/1e6:.2f} Million")
    print(f"Market Value of Debt: {market_debt/1e6:.2f} Million")

    market_equity = cost_of_capital_calculator.calculate_market_value_of_equity(
        price=latest_data.price,
        shares_outstanding=latest_data.shares_outstanding
    )
    print(f"Market Value of Equity: {market_equity/1e6:.2f} Million")

    debt_to_equity_ratio = ttm_data.book_debt / market_equity if market_equity != 0 else 0
    levered_beta = cost_of_capital_calculator.calculate_levered_beta(
        unlevered_beta=unlev_beta,
        debt_to_equity_ratio=debt_to_equity_ratio,
        tax_rate=assumptions.tax_rate
    )
    print(f"Levered Beta for the Company: {levered_beta}")

    calculated_equity_cost = cost_of_capital_calculator.calculate_equity_cost(
        risk_free_rate=assumptions.risk_free_rate,
        beta=levered_beta,
        equity_risk_premium=0.0527
    )
    
    print(f"Calculated Equity Cost: {calculated_equity_cost:.2%}")

    equity_weight = 1 - debt_to_equity_ratio / (1 + debt_to_equity_ratio)
    debt_weight = 1 - equity_weight

    print(f"Equity Weight: {equity_weight:.2%}")
    print(f"Debt Weight: {debt_weight:.2%}")

    wacc = cost_of_capital_calculator.calculate_wacc(
        equity_cost=calculated_equity_cost,
        debt_cost=calculated_debt_cost,
        equity_weight=equity_weight,
        debt_weight=debt_weight,
        tax_rate=assumptions.tax_rate
    )
    print(f"WACC: {wacc:.2%}")

    invested_capital = ttm_data.book_equity + ttm_data.book_debt - ttm_data.cash + rd_asset_value
    #st.metric(label="Cap",value=f"{(ttm_data.book_equity+ttm_data.book_debt)/1e6:.0f} M")
    #st.metric(label="Cash",value=f"{ttm_data.cash/1e6:.0f} M")
    #st.metric(label="RD",value=f"{rd_asset_value/1e6:.0f} M")
    #st.metric(label="Invested",value=f"{invested_capital/1e6:.0f} M")

    #===============================================
    # Forecasting
    #===============================================
    forecast_engine = ForecastEngine()
    forecast = forecast_engine.forecast(
        financial_data=ttm_data,
        assumptions=assumptions
    )
    # print("Revenue Forecast for Next 10 Years:")
    # for i, rev in enumerate(forecast.revenue, 1):
    #     print(f"Year {i}: {rev/1e6:.2f} Million")
    
    #===============================================
    # Valuation
    #===============================================
    valuation_engine = DCFValuationEngine()
    mature_erp = st.sidebar.number_input(
        label="Mature Market ERP",
        value=4.23
    )
    value_data = valuation_engine.run_valuation(
        forecast=forecast,
        assumptions=assumptions,
        cost_of_capital=wacc,
        shares_outstanding=historical_data.shares_outstanding,
        terminal_disc_rate = (mature_erp + risk_free) / 100
    )
    # print(f"Calculated Intrinsic Value per Share: {intrinsic_value:.2f}")

    #===============================================
    # PE Calculation
    #===============================================
    per_calculator = PERCalculator()
    pe_ratio = per_calculator.calculate_historical_per(
        price_history = historical_data.price_history*fx_rate,
        net_income_history=historical_data.net_income,
        net_income_ttm = ttm_data.net_income,
        shares_outstanding=latest_data.shares_outstanding
    )

    #===============================================
    # Current Financial Metrics
    #===============================================
    metrics = FinancialMetrics()
    time_to_last_10k = pd.to_datetime(raw_data["info"]["mostRecentQuarter"], unit="s") - pd.to_datetime(raw_data["info"]["lastFiscalYearEnd"], unit="s")
    time_to_last_10k = round(time_to_last_10k.days/365*4,0)/4
    metrics_data = metrics.financial_metrics(
        historical_data, ttm_data, rd_amortization, time_to_last_10k)
    
    #===============================================
    # Report Generation
    #===============================================
    # (This section can be expanded to generate a comprehensive report with all the calculated metrics and
    # forecasts, including visualizations of the cash flow projections and sensitivity analyses.)
    report_generator = ReportGenerator()
    report_generator.generate_report(
        forecast, 
        pe_ratio, 
        metrics_data,
        wacc, 
        invested_capital,
        value_data, 
        latest_data.price,
        fx_rate
        )

if __name__ == "__main__":
    main()