# ByDate – Goal-Based Savings Planner

I developed ByDate for **PMx 2027 at IIT Guwahati** as a proposed feature for Groww. I used **HTML, CSS and JavaScript** to build the interactive planner and **Python** to verify the financial calculations.

[Try the live prototype](https://bydate-planner.netlify.app/)

## Business Problem

A first-time earner can save every month and still fall short of a planned purchase. The price may go up, or an unexpected expense may leave less money to put aside.

- How much do I need to save each month to buy something by a specific date?
- If my monthly budget stays the same, how long will I have to wait?
- What happens to my plan if I miss a deposit or the price changes?

## Project Objectives

- Estimate the future cost of a purchase and compare it with projected savings.
- Show how a change in income, prices or investment returns affects the original plan.
- Let users compare the outcomes of accepting or declining a proposed change.

## Tech Stack

| Tool | Purpose |
| --- | --- |
| HTML & CSS | Responsive layout, input forms and results screens |
| JavaScript | Monthly projections, scenario analysis and user interactions |
| SVG | Interactive chart comparing savings with the purchase price |
| Python | A second implementation of the financial model |
| Node.js | Running the JavaScript model alongside Python for verification |
| Netlify | Hosting the live prototype |

## Project Workflow

### 1. Goal Setup

Users enter the current price, months until purchase, existing savings and monthly budget. The planner also asks about income stability, emergency savings and willingness to accept a loss.

### 2. Financial Modelling

The model tracks savings and debt fund balances separately. It applies growth to the existing balance before adding each month’s deposit. It then calculates the minimum monthly contribution required to meet the deadline.

### 3. Scenario Analysis

The **What if** section lets users explore nine scenarios, including a price increase, two months without pay and a change in interest rates. Each scenario starts from the original plan so users can isolate its effect.

### 4. Model Verification

The verification script compares the JavaScript and Python results across 10 scenarios, including the original plan. All **3,000 numerical comparisons** passed for the sample case.

## Prototype Preview

<img src="screens/progress.jpg" width="265" alt="Savings and projected purchase price by month"> <img src="screens/decision.jpg" width="265" alt="Comparing the outcomes of accepting and declining an allocation change">

To try it, open **What if**, choose **First year price rises 10%** and select **Review decision**. Declining keeps the previous allocation until the next review. The higher purchase price still applies.

## Key Findings

### Can Aarav afford the purchase in two years?

In the PMx case, Aarav has ₹40,000 saved and can set aside ₹3,000 a month for a purchase that costs ₹1,20,000 today.

- At 5% annual inflation, the purchase price reaches **₹1,32,300** in two years.
- His projected savings reach **₹1,19,229**, leaving a **₹13,071 shortfall**.
- To meet the original deadline, he would need to save **₹3,523 a month**.
- If ₹3,000 is his limit, the first affordable date moves from **month 24 to month 29**.

### Which changes matter most?

A 15% fall in equity prices has no direct effect on Aarav’s plan because it holds no shares. If the price rises by 10% in year one and 5% in year two, he needs **₹4,590 per month** for the final 12 months.

The example uses the PMx 2027 Round 1 brief, pages 12–13. It assumes annual growth of 3% in savings and 7% in a debt fund. The debt allocation starts at 80%, falls to 50% after month 12 and reaches zero after month 18, assuming approval at each review. Taxes and fees are excluded.

## Product Impact

The example shaped a key design decision. When the required deposit exceeds the user’s budget, ByDate also shows the earliest affordable date. This lets someone see what waiting would cost before committing more money each month.

## Repository Structure

- [index.html](index.html) – Page layout and styling
- [engine.js](engine.js) – Savings projections and scenario calculations
- [ui.js](ui.js) – Forms, charts and decision history
- [model/engine.py](model/engine.py) – Python financial model
- [model/verify.py](model/verify.py) – Automated comparison tests
- [screens/](screens/) – Prototype screenshots
- [bike.png](bike.png) – Illustration for the sample goal

## Running the Project

Open `index.html` in a browser. Refreshing the page clears the current session.

To run the checks, install Python 3.10+ and Node.js 18+, then run the following command from the project folder.

```sh
python model/verify.py
```

## Skills Demonstrated

- Product design and prototyping
- Financial modelling and scenario analysis
- Frontend development and data visualisation
- Automated testing across JavaScript and Python

## Author

**Shivam Nathani**  
Mechanical Engineering, IIT Guwahati

ChatGPT assisted with research, modelling, code and the illustration. The prototype uses local rules, has no affiliation with Groww and cannot place orders or move money. All figures are hypothetical.
