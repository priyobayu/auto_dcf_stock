class FinancialData:

    def __init__(
        self,
        revenue=None,
        operating_income=None,
        net_income=None,
        cash=None,
        shares_outstanding=None,
        interest_expense = None,
        pretax_income = None,
        tax_provision = None,
        book_equity = None,
        book_debt = None,
        rd_expenses = None,
        price = None,
        price_history = None
    ):

        self.revenue = revenue
        self.operating_income = operating_income
        self.net_income = net_income
        self.cash = cash
        self.shares_outstanding = shares_outstanding
        self.interest_expense = interest_expense
        self.pretax_income = pretax_income
        self.tax_provision = tax_provision
        self.book_equity = book_equity
        self.book_debt = book_debt
        self.rd_expenses = rd_expenses
        self.price = price
        self.price_history = price_history