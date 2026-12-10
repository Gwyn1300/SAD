import pandas as pd
import scipy.stats as st

n = 50
x1 = st.norm.rvs(loc=0, scale=1, size=n)
x2 = st.chi2.rvs(3, size=n)
x3 = st.uniform.rvs(loc=0, scale=1, size=n)

df = pd.DataFrame({
    "x1": x1,
    "x2": x2,
    "x3": x3
})

df.to_excel("data.xlsx")
