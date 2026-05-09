from fastapi import FastAPI, HTTPException
from datetime import date
from backend  import db_helper
from pydantic import BaseModel


class DateRange(BaseModel):
    start_date: date
    end_date: date

class Expense(BaseModel):
    amount: float
    category: str
    notes: str



class Budget(BaseModel):
    category: str
    month: date
    budget_amount: float



app = FastAPI()

@app.get("/expenses/{expense_date}", response_model=list[Expense])
def get_expenses(expense_date: date):
    expenses = db_helper.fetch_expenses_for_date(expense_date)
    return expenses


@app.post("/expenses/{expense_date}")
def add_or_update_expenses(expense_date: date, expenses: list[Expense]):
    db_helper.delete_expenses_for_date(expense_date)
    for expense in expenses:
        db_helper.insert_expense(expense_date, expense.amount, expense.category, expense.notes)
        
    return {"message": "Expenses updated successfully"}


@app.post("/analytics/")
def get_analytics(date_range: DateRange):
    data = db_helper.fetch_expense_summary(date_range.start_date, date_range.end_date)
    if data is None:
        raise HTTPException(status_code=404, detail="No data found for the given date range")
    

    total = sum(item['total'] for item in data)

    breakdown = {}
    for item in data:
        category = item['category']
        amount = item['total']
        breakdown[category] = {
            "amount": amount,
            "percentage": (amount / total) * 100 if total > 0 else 0
        }


    return breakdown    



@app.post("/analytics/monthly")
def get_monthly_analytics(date_range: DateRange):
    data = db_helper.fetch_monthly_expense_summary(
        date_range.start_date,
        date_range.end_date
    )

    if data is None:
        raise HTTPException(status_code=404, detail="No data found")

    return data


@app.post("/budget")
def create_budget(budget: Budget):

    db_helper.set_budget(
        budget.category,
        budget.month,
        budget.budget_amount
    )

    return {"message": "Budget saved successfully"}


@app.get("/budget/{month}")
def get_budget_analysis(month: date):

    data = db_helper.fetch_budget_vs_actual(month)

    if not data:
        raise HTTPException(status_code=404, detail="No budget data found")

    result = []

    for item in data:

        budget = float(item["budget_amount"])
        spent = float(item["spent"])

        remaining = None if budget == 0 else budget - spent

        result.append({
            "category": item["category"],

            "budget":
                None if budget == 0
                else float(budget),

            "spent": float(spent),

            "remaining":
                None if remaining is None
                else float(remaining)
        })

    return result