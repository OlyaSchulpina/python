
"""H0 — в городской местности средняя по регионам разность показателей
смертности от рака между мужчинами и женщинами равна нулю.
#H1 — средняя смертность между мужчинами и женщинами отличается
"""
import pandas as pd
from scipy import stats

dataset = pd.read_csv("USRegionalMortality.csv")

urban_cancer = dataset[(dataset["Cause"] == "Cancer") & (dataset["Status"] == "Urban")]

pairs = urban_cancer.pivot(index="Region", columns="Sex", values="Rate")
pairs = pairs.dropna(subset=["Male", "Female"])

men = pairs["Male"]
women = pairs["Female"]

print(f"Средняя по регионам смертность мужчин: {men.mean():.2f} на 100 000")
print(f"Средняя по регионам смертность женщин: {women.mean():.2f} на 100 000")

t, p = stats.ttest_rel(men, women)

print(f"t-статистика: {t}")
print(f"p-value: {p}")

if p < 0.05:
    print("H0 отвергается. Различие статистически значимо.")
else:
    print("Нет оснований отвергать H0 при уровне значимости 0,05.")
