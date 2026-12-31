"""Five-year scenarios in rupees. Formatting belongs to the caller."""
from math import expm1, log1p


def monthly_payment(principal_rupees, annual_percent, term_months):
    monthly_rate = annual_percent / 1200
    if monthly_rate == 0:
        return principal_rupees / term_months
    return principal_rupees * monthly_rate / -expm1(-term_months * log1p(monthly_rate))


def remaining_debt(payment_rupees, annual_percent, remaining_months):
    if remaining_months <= 0:
        return 0.0
    monthly_rate = annual_percent / 1200
    if monthly_rate == 0:
        return payment_rupees * remaining_months
    return payment_rupees * -expm1(-remaining_months * log1p(monthly_rate)) / monthly_rate


def cash_flow(monthly_rent_rupees, monthly_cost_rupees, payment_rupees):
    return monthly_rent_rupees - monthly_cost_rupees - payment_rupees


def scenario(*, price_lakh, down_percent, annual_percent, term_months,
             growth_percent, monthly_rent_rupees, monthly_cost_rupees):
    price = price_lakh * 100000
    deposit = price * down_percent / 100
    payment = monthly_payment(price - deposit, annual_percent, term_months)
    net = cash_flow(monthly_rent_rupees, monthly_cost_rupees, payment)
    debt = remaining_debt(payment, annual_percent, term_months - 60)
    future = price * (1 + growth_percent / 100) ** 5
    gain = future - debt - deposit + net * 60
    return price, payment, net, debt, future, gain
