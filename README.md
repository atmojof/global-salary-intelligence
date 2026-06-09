# Global Salary Intelligence Dashboard ✈️

An interactive compensation and relocation analytics toolkit that normalizes international tech salaries against local cost-of-living metrics, runs progressive tax equations in real-time, and evaluates relocation offers side-by-side using discretionary savings targets.

Built as part of the **Level 2 - Public Utility Projects Portfolio**.

---

## 🚀 Key Features

1. **Global Tech Hub Compensation Map**
   * Preloads structured gross annual base salaries for roles like *Software Engineer*, *Data Scientist*, *Product Manager*, and *Data Analyst*.
   * Covers 7 core international tech hubs: **Singapore**, **US (San Francisco & New York)**, **Indonesia (Jakarta)**, **Germany (Berlin)**, **UK (London)**, and **Japan (Tokyo)**.
   * Renders grouped Plotly bar charts comparing base rates and scatter plots mapping salaries against cost of living indices (relative to NYC).

2. **Progressive Local Tax Scanners**
   * Implements high-fidelity progressive tax brackets and mandatory social/health contributions for each target location.
   * Accounts for Singapore's foreign levy, US Federal + State FICA deductions, Indonesia's BPJS caps, Germany's progressive rates + social security, UK National Insurance brackets, and Japan's combined national, local resident, and Shakai Hoken taxes.

3. **Take-Home Allocation Breakdowns**
   * Visualizes Gross Income distribution using interactive Plotly pie charts, separating taxes, rent, living expenses, and net savings.
   * Features slider adjusters to customize monthly rent or lifestyle expenses and observe real-time budget effects.

4. **Interactive Relocation Offer Evaluator**
   * Custom calculator comparing a user's current country/salary against a target offer.
   * Computes a **Relocation Rating** ("Highly Recommended", "Recommended", "Neutral", "Financial Downgrade") based on the net savings delta and adjusted purchasing power.
   * Renders side-by-side financial metric blocks and grouped Plotly comparison charts.

---

## 📂 Repository Structure

```directory
global-salary-intelligence/
├── streamlit_app.py          # Main entrypoint, global base salary maps, and CoL scatter plots
├── requirements.txt          # Python dependencies
├── LICENSE                   # MIT License
├── README.md                 # Project documentation
├── pages/
│   ├── 1_💸_Tax_&_Take_Home.py   # Progressive tax bracket table & gross salary breakdown charts
│   └── 2_✈️_Relocation_Analyzer.py # Relocation offer comparator calculator & comparison charts
└── utils/
    ├── __init__.py           # Package initializer
    ├── salary_engine.py      # Base datasets, progressive tax equations, and relocation logic
    └── styles.py             # Purple/indigo glassmorphic CSS rules & layout helpers
```

---

## 🛠️ Setup & Local Installation

### Prerequisites
Make sure Python 3.9+ is installed on your system.

### 1. Clone the Repository
```bash
git clone https://github.com/atmojof/global-salary-intelligence.git
cd global-salary-intelligence
```

### 2. Set Up Virtual Environment & Dependencies
```bash
python -m venv venv
# On Windows
venv\Scripts\activate
# On macOS/Linux
source venv/bin/activate

pip install -r requirements.txt
```

### 3. Run the Streamlit Application
```bash
streamlit run streamlit_app.py
```

The application will launch in your default web browser (typically at `http://localhost:8501`).

---

## ⚡ Tech Stack & Architecture

* **Frontend & Dashboard**: [Streamlit](https://streamlit.io/)
* **Plotting**: [Plotly Express & Graph Objects](https://plotly.com/python/)
* **Mathematical Modeling**: Custom progressive tax algorithms and Numbeo Cost-of-Living index equations.
* **Data Processing**: Pandas and NumPy.

---

## 🎯 Recruiter Highlights

* **High-Fidelity Financial Models**: Progressive local tax formulas are modeled to simulate real net income after taxes, resident surcharges, and social insurances.
* **Purchasing Power Parity (PPP) Metrics**: Provides a relative Salary vs. Cost of Living index scatter plot to identify high-margin locations (where relative pay exceeds local relative costs).
* **Zero External API Dependencies**: Calculates all tax, currency conversion, and expense offsets in-memory, ensuring sub-second response times.

---

**Candidate:** FIRMAN (Analytics Engineer / Data Scientist)  
**Project Link:** [https://github.com/atmojof/global-salary-intelligence](https://github.com/atmojof/global-salary-intelligence)
