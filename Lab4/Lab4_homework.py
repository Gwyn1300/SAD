import math
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import scipy
from scipy import stats
from scipy.stats import norm
import os
import seaborn as sns

def if_a(p_value, a):
    if(p_value>a):
        return "H0 принимаем, H1 отвергаем", True
    return "H1 принимаем, H0 отвергаем", False

alpha = 0.03

doc = pd.read_excel(".\\Lab4\\CHISLO_DOCTORS_2.xlsx", sheet_name='FO_2')
doc_year = pd.read_excel(".\\Lab4\\CHISLO_DOCTORS_2.xlsx", sheet_name='FO_2_year')
print(doc_year.head())

years=doc_year["Год"]
regions = doc_year.columns[2:]

samples_year = {}

for index, row in doc_year.iterrows():
    year = row["Год"]
    samples_year[year] = row[regions].dropna().to_numpy(dtype=float)

for year in years:
    plt.plot(regions,samples_year[year])

plt.legend(years)
plt.show()

plt.clf()

samples_year_norm = {}

for year in years:
    sample = samples_year[year]

    fig, axes = plt.subplots(
        3, 1,
        figsize=(10, 8),
        gridspec_kw={'height_ratios': [3, 1, 1]}
    )

    axes[0].hist(sample, bins='sturges', edgecolor='black')
    axes[0].set_title(f'Распределение показателя: {year}')
    axes[0].set_xlabel('Число врачей на 10000 человек')
    axes[0].set_ylabel('Частота')
    axes[0].grid(axis='y', alpha=0.3)

    sns.boxplot(x = sample, ax=axes[1])
    axes[1].set_title('Диаграмма размаха')
    axes[1].set_xlabel('Число врачей на 10000 человек')

    mean = np.mean(sample)
    std = np.std(sample)
    median = np.median(sample)
    skew = stats.skew(sample, bias=False)
    kurt = stats.kurtosis(sample, bias=False)
    stat_sw, p_sw = stats.shapiro(sample)
    res, norm = if_a(p_sw, alpha)
    samples_year_norm[year] = [sample, norm, mean, std, skew, kurt]

    axes[2].axis('off')
    axes[2].text(
        0.05, 0.8,
        f'Среднее: {mean:.3f}\n'
        f'Стандартное отклонение: {std:.3f}\n'
        f'Медиана: {median:.3f}\n'
        f'Асимметрия: {skew:.3f}\n'
        f'Эксцесс: {kurt:.3f}\n'
        f'H0: Распределение числа врачей на 10000 человек является нормальным\n'
        f'H1: Распределение числа врачей на 10000 человек не является нормальным\n'
        f'Уровень значимости alpha = {alpha}\n'
        f'p-value = {p_sw} => {res}',
        fontsize=11,
        verticalalignment='top'
    )
    
    plt.tight_layout()
    plt.show()

doc_sosed_year = pd.read_excel(".\\Lab4\\CHISLO_DOCTORS_2.xlsx", sheet_name='FO_2_sosed_year')
regions_sosed = doc_sosed_year.columns[2:]

samples_sosed_year = {}

for index, row in doc_sosed_year.iterrows():
    year = row["Год"]
    samples_sosed_year[year] = row[regions_sosed].dropna().to_numpy(dtype=float)

samples_year_sosed_norm = {}

for year in years:
    sample = samples_sosed_year[year]
    mean = np.mean(sample)
    std = np.std(sample)
    median = np.median(sample)
    skew = stats.skew(sample, bias=False)
    kurt = stats.kurtosis(sample, bias=False)
    stat_sw, p_sw = stats.shapiro(sample)
    res, norm = if_a(p_sw, alpha)
    samples_year_sosed_norm[year] = [sample, norm, mean, std, skew, kurt]

test = None
for year in years:
    print(f'M(ЮФО_{year}) = {samples_year_norm[year][2]}\nM(ПФО_{year})={samples_year_sosed_norm[year][2]}')
    print(f'H0: M(ЮФО_{year}) = M(ПФО_{year})')
    if(samples_year_norm[year][2] > samples_year_sosed_norm[year][2]):
        print(f'H1: M(ЮФО_{year}) > M(ПФО_{year})')
        if(samples_year_norm[year][1] and samples_year_sosed_norm[year][1]):
                if(samples_year_norm[year][3] == samples_year_sosed_norm[year][3]):
                    test = scipy.stats.ttest_ind(samples_year_norm[year][0], 
                                                        samples_year_sosed_norm[year][0], 
                                                        equal_var = True, 
                                                        alternative = 'greater' )
                    print(f'Использовался t-критерий Стьюдента для независимых выборок')
                else:
                    test = scipy.stats.ttest_ind(samples_year_norm[year][0],
                                                samples_year_sosed_norm[year][0],
                                                equal_var = False,
                                                alternative = 'greater')
                    print(f'Использовался t-критерий Уэлча')
        else:
            test = scipy.stats.mannwhitneyu(samples_year_norm[year][0], samples_year_sosed_norm[year][0])
            print(f'Использовался U-критерий Манна — Уитни')
    else:
        print(f'H1: M(ЮФО_{year}) < M(ПФО_{year})')
        if(samples_year_norm[year][1] and samples_year_sosed_norm[year][1]):
                if(samples_year_norm[year][3] == samples_year_sosed_norm[year][3]):
                    test = scipy.stats.ttest_ind(samples_year_norm[year][0], 
                                                        samples_year_sosed_norm[year][0], 
                                                        equal_var = True, 
                                                        alternative = 'less' )
                    print(f'Использовался t-критерий Стьюдента для независимых выборок')
                else:
                    test = scipy.stats.ttest_ind(samples_year_norm[year][0], 
                                                 samples_year_sosed_norm[year][0], 
                                                 equal_var = False,
                                                 alternative = 'less')
                    print(f'Использовался t-критерий Уэлча')
        else:
            test = scipy.stats.mannwhitneyu(samples_year_norm[year][0], samples_year_sosed_norm[year][0])
            print(f'Использовался U-критерий Манна — Уитни')
    
    res, norm = if_a(test.pvalue, alpha)
    print(f'{res}\n p_value = {test.pvalue}\n\n')


stat_2015 = samples_year[2015]
stat_2021 = samples_year[2021]

print(f'{"Регион":<35} {"2015":>12} {"2021":>12}')
print('-' * 62)

for i in range(len(stat_2015)):
    print(f'{regions[i]:<35} {stat_2015[i]:>12.3f} {stat_2021[i]:>12.3f}')

d = stat_2015-stat_2021
print(d)


stat_sw, p_sw_d = stats.shapiro(d)
test_par = None
res = if_a(p_sw_d, alpha)[1]
h1=0
if(res):
    print('Распределение вектора D нормально')
    if(np.mean(stat_2015)<np.mean(stat_2021)):
        test_par = scipy.stats.ttest_rel(stat_2015, stat_2021, alternative = 'less')
    else:
        test_par = scipy.stats.ttest_rel(stat_2015, stat_2021, alternative = 'greater')
        h1 = 1
else:
    print('Распределение вектора D существенно отличается от нормаленого')
    if(np.mean(stat_2015)<np.mean(stat_2021)):
        test_par = scipy.stats.wilcoxon(stat_2015, stat_2021, alternative = 'less')
    else:
        test_par = scipy.stats.wilcoxon(stat_2015, stat_2021, alternative = 'greater')
        h1=1

if(if_a(test_par.pvalue, alpha)[1]):
    print("По результатам проверки статистической гипотезы не обнаружено статистически значимых изменений в уровне обеспеченности врачами в Южном федеральном округе между 2015 и 2021 годами.")

else:
    if(h1 == 0):
        print(f"По результатам проверки статистической гипотезы установлено, что на уровне значимости {alpha} между 2015 и 2021 годами уровень обеспеченности врачами в Южном федеральном округе увеличится.")
    else:
        print(f"По результатам проверки статистической гипотезы установлено, что на уровне значимости {alpha} между 2015 и 2021 годами уровень обеспеченности врачами в Южном федеральном округе уменьшился.")  


doc_rus = pd.read_excel(".\\Lab4\\CHISLO_DOCTORS_2.xlsx", sheet_name='ITOG')
samples_rus = {}

for index, row in doc_rus.iterrows():
    year = row["Год"]
    samples_rus[year] = row["Российская Федерация"]

for year in years:
    sample = samples_year[year]
    russia_value = samples_rus[year]

    print(f'Год: {year}')
    print(f'H0: M(ЮФО_{year}) = {russia_value}')
    if(np.mean(sample) > russia_value):
        print(f'H1: M(ЮФО_{year}) > {russia_value}')
        if samples_year_norm[year][1]:
            test = scipy.stats.ttest_1samp(
                sample,
                popmean=russia_value,
                alternative='greater'
            )
            print('Использовался одновыборочный t-критерий Стьюдента')
        else:
            test = scipy.stats.wilcoxon(
                sample - russia_value,
                alternative='greater'
                )
            print('Использовался критерий Уилкоксона')
    
    else:
        print(f'H1: M(ЮФО_{year}) < {russia_value}')

        if samples_year_norm[year][1]:
            test = scipy.stats.ttest_1samp(
                sample,
                popmean=russia_value,
                alternative='less'
            )
            print('Использовался одновыборочный t-критерий Стьюдента')
        else:
            test = scipy.stats.wilcoxon(
                sample - russia_value,
                alternative='less'
            )
            print('Использовался критерий Уилкоксона')

    res, norm = if_a(test.pvalue, alpha)

    mean_yufo = np.mean(sample)

    if norm:
        if mean_yufo > russia_value:
            print('Обеспеченность врачами в ЮФО статистически значимо выше общероссийского уровня.\n')
        else:
            print('Обеспеченность врачами в ЮФО статистически значимо ниже общероссийского уровня.\n')
    else:
        print('Нельзя утверждать, что обеспеченность врачами в ЮФО отличается от общероссийского уровня.\n')



doc_sosed_2_year = pd.read_excel(".\\Lab4\\CHISLO_DOCTORS_2.xlsx", sheet_name='FO_2_sosed2_year')
regions_sosed_2 = doc_sosed_2_year.columns[2:]

samples_sosed_2_year = {}

for index, row in doc_sosed_2_year.iterrows():
    year = row["Год"]
    samples_sosed_2_year[year] = row[regions_sosed_2].dropna().to_numpy(dtype=float)

samples_year_sosed_2_norm = {}

print(samples_sosed_2_year.keys())
print(years.tolist())

for year in years:
    sample = samples_sosed_2_year[year]
    mean = np.mean(sample)
    std = np.std(sample)
    median = np.median(sample)
    skew = stats.skew(sample, bias=False)
    kurt = stats.kurtosis(sample, bias=False)
    stat_sw, p_sw = stats.shapiro(sample)
    res, norm = if_a(p_sw, alpha)
    samples_year_sosed_2_norm[year] = [sample, norm, mean, std, skew, kurt]

for year in years:
    sample_1 = samples_year[year]
    sample_2 = samples_sosed_year[year]
    sample_3 = samples_sosed_2_year[year]

    print(f'Год: {year}')

    print('H0: Распределения показателя X во всех трёх Федеральных округах одинаковы.')
    print('H1: Распределение показателя X хотя бы в одном Федеральном округе отличается.')

    test_3 = scipy.stats.kruskal(
        sample_1,
        sample_2,
        sample_3
    )

    print('Использовался критерий Краскела — Уоллиса')

    res, norm = if_a(test_3.pvalue, alpha)

    print(res)
    print(f'H-статистика = {test_3.statistic:.5f}')
    print(f'p-value = {test_3.pvalue:.5f}')

    if test_3.pvalue <= alpha:
        result = 'Макрорегионы статистически неоднородны.'
    else:
        result = 'Нет оснований считать макрорегионы статистически неоднородными.'

    print(result)

    # Построение боксплотов
    plt.figure(figsize=(10, 6))

    sns.boxplot(data=[
        sample_1,
        sample_2,
        sample_3
    ])

    plt.xticks(
        [0, 1, 2],
        ['ЮФО', 'ПФО', 'СКФО']
    )

    plt.title(f'Сравнение распределений показателя X за {year} год')
    plt.ylabel('Число врачей на 10 тысяч человек')
    plt.xlabel('Федеральные округа')

    # Результат проверки гипотезы на графике
    plt.figtext(
        0.5, 0.01,
        f'{result}\np-value = {test_3.pvalue:.5f}, alpha = {alpha}',
        ha='center',
        fontsize=11
    )

    plt.tight_layout(rect=[0, 0.1, 1, 1])
    plt.show()

    print('-' * 60)