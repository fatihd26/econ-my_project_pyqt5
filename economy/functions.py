import overrides
import pandas as pd
import numpy as np
import yfinance as yf
from PyQt5.QtWidgets import QTableWidgetItem, QTableWidget


def findTicker(ticker:str,start_year:str, start_month:str, end_year:str, end_month:str):
    months = ["Ocak", "Şubat", "Mart", "Nisan", "Mayıs", "Haziran",
              "Temmuz", "Ağustos", "Eylül", "Ekim", "Kasım", "Aralık"]

    start_month_index = months.index(start_month)+1
    end_month_index = months.index(end_month)+1

    state_start = start_month_index > 9
    state_end = end_month_index > 9

    if (state_start):
        start_date = start_year+"-"+str(start_month_index)+"-"+"01"
    else:
        start_date = start_year+"-"+"0"+str(start_month_index)+"-"+"01"
    if (state_end):
        end_date = end_year+"-"+str(end_month_index)+"-"+"01"
    else:
        end_date = end_year+"-"+"0"+str(end_month_index)+"-"+"01"




    try:
        data = yf.download(ticker, start=start_date, end=end_date)


        if data is None or data.empty:
            profit_percent = 'Bulunamadı'
        else:
            if "USD" in ticker:
                usd_try = yf.download("USDTRY=X", start=start_date, end=end_date)

                usd_try_start_rate = usd_try['Close'].iloc[0].values
                usd_try_end_rate = usd_try['Close'].iloc[-1].values

                start_price = data['Close'].iloc[0].values
                end_price = data['Close'].iloc[-1].values
                profit_percent = ((end_price*usd_try_end_rate - start_price*usd_try_start_rate) / (start_price * usd_try_start_rate))*100
            else:
                start_price = data['Close'].iloc[0].values
                end_price = data['Close'].iloc[-1].values
                profit_percent = ((end_price - start_price) / start_price) * 100

    except Exception as e:
        profit_percent = 'Tekrar Deneyin'

    return profit_percent
def calculateRealRatio(nominal_raito:float,inflation_ratio:float)-> float:
    real_ratio = ((1.0+nominal_raito)/(1.0+inflation_ratio)) -1.0
    return real_ratio
def calculateRealProfit(real_raito:float,investing_profit:float)->float:
    real_profit = investing_profit*(1.0+real_raito)
    return real_profit
def calculateInflation(start_year: str, start_month: str, end_year: str, end_month: str) -> float:
    # CSV dosyasının yolu
    csv_path = 'C:\\MyPyProjects\\engineeringEconomy\\economy\\pivot.csv'
    data = pd.read_csv(csv_path)
    data = data.set_index(data.columns[0])

    if (start_year != end_year):

        data1 = data.loc[int(start_year),start_month:]
        data2 = data.loc[int(start_year)+1 :int(end_year) - 1, 'Ocak':]
        data3 = data.loc[int(end_year),:end_month]

        data1 = data1.values
        data1 = data1[1:]
        data2 = data2.values
        data3 = data3.values

        data = np.concatenate([data1.flatten(),data2.flatten(),data3.flatten()])

        del data1
        del data2
        del data3

        inflation_ratio = np.prod(1.0+data/100.0)-1.0


    else:
        data1 = data.loc[int(start_year), start_month:end_month]

        data1 = data1.values

        data1 = data1.flatten()
        data1 = data1[1:]

        data = data1
        del data1

        inflation_ratio = np.prod(1.0 + (data / 100.0)) - 1.0

    return inflation_ratio
def calculateProjectCashFlow(table_widget:QTableWidget,investment_value:float,inflation_ratio:float,period:int):
    investment_value = float(investment_value)
    tdf = table_widget.to_dataframe()

    if inflation_ratio is not None and inflation_ratio != 0.0:

        inflation_ratio =inflation_ratio/100.0

        tdf.loc['Gelirler',:] = tdf.loc['Gelirler',0]
        tdf.loc['Giderler', :] = tdf.loc['Giderler', 0]

        for i in range(len(tdf.columns)):

            tdf.loc['Gelirler', i] = tdf.loc['Gelirler', i]*pow((1.0+inflation_ratio),i)
            tdf.loc['Giderler', i] = tdf.loc['Giderler', i] * pow((1.0 + inflation_ratio), i)

            print(pow((1.0+inflation_ratio),i))


        tdf.loc['Vergi %', :] = tdf.loc['Vergi %', 0]
        tdf.loc['Faiz %', :] = tdf.loc['Faiz %', 0]

    else:
        print("Enflasyon Oranı %0")

    tdf.loc['Kazanç', :] = tdf.loc['Gelirler', :] - tdf.loc['Giderler', :]
    tdf.loc['Amortisman', :] = investment_value / float(tdf.shape[1])
    tdf.loc['Vergi Ö.K', :] = tdf.loc['Kazanç', :] - tdf.loc['Amortisman', :]
    tdf.loc['Vergi', :] = (tdf.loc['Vergi %', :] / 100.0) * (tdf.loc['Vergi Ö.K', :])
    tdf.loc['Vergi S.K', :] = tdf.loc['Vergi Ö.K', :] - tdf.loc['Vergi', :]
    tdf.loc['Nakit Akışı', :] = tdf.loc['Amortisman', :] + tdf.loc['Vergi S.K', :]

    if len(tdf.columns) > 1:
        for i in range(len(tdf.columns)):
            tdf.loc['P/F', i] = 1.0 / pow(1.0 + tdf.loc['Faiz %', i] / 100.0, int(i + 1))
    elif len(tdf.columns) == 1:
        tdf.loc['P/F', 0] = 1.0 / pow(1.0 + tdf.loc['Faiz %', 0] / 100.0, int(period ))

    tdf.loc['Şimdiki Değer', :] = tdf.loc['Nakit Akışı', :] * tdf.loc['P/F', :]
    tdf.loc['İndirgenmiş Nakit Akışı', 0] = tdf.loc['Şimdiki Değer', :].sum()

    tdf = round(tdf, 2)

    table_widget.setVerticalHeaderLabels(tdf.index.astype(str))
    for row in range(tdf.shape[0]):
        for col in range(tdf.shape[1]):
            value = str(tdf.iloc[row, col])
            table_widget.setItem(row, col, QTableWidgetItem(value))






