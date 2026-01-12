import pandas as pd
import os
import numpy as np
import sqlite3

from PyQt5.QtWidgets import (
    QApplication, QWidget, QVBoxLayout, QGridLayout, QLabel, QLineEdit,
    QComboBox, QPushButton, QTableWidget, QTableWidgetItem, QToolBar, QAction, QMainWindow, QButtonGroup, QMenu,
    QSystemTrayIcon, QGraphicsView, QInputDialog, QScrollArea, QListView, QListWidget, QListWidgetItem, QDockWidget,
    QTextEdit, QHeaderView, QFrame, QMessageBox
)
from PyQt5.QtGui import QPalette, QBrush, QLinearGradient, QColor, QFont, QDoubleValidator, QIcon, QPainter, QBrush, \
    QPen, QPolygonF, QIntValidator, QDrag, QStandardItemModel, QCursor
from PyQt5.QtCore import Qt, QTimer, QStringListModel, QModelIndex, QPoint, QRect, QMimeData, QItemSelectionModel, \
    QRectF, QEvent
import sys
import datetime
class GradientWindow(QWidget):
    period = ""
    month = 0
    year = 0
    net_future_value = 0.0
    net_present_value = 0.0
    base_alternatives = pd.DataFrame(columns=["Alternatifler",
                                              "Periyot", "Yatırılan",
                                              "Gelecek Değer",
                                              "Gerçek Kazanç Oranı"], index=[1])
    base_alternatives_count = 0
    def __init__(self):
        super().__init__()

        self.setWindowIcon(QIcon(os.getcwd()+"\\icons\\window_icon.png"))

        self.alternatives = pd.DataFrame(columns=["Alternatifler",
                                                  "Periyot","Yatırılan",
                                                  "Gelecek Değer",
                                                  "Gerçek Kazanç Oranı"],index=[1])
        self.alternatives_count = 0

        self.setWindowTitle("Yatırım Hesaplama Arayüzü")
        self.setGeometry(100, 100, 700, 600)

        self.internet_connect_message_box = QMessageBox()
        self.internet_connect_message_box.setText("internet bağlantısını kontrol edin!")
        self.internet_connect_message_box.setStandardButtons(QMessageBox.Ok | QMessageBox.Cancel)

        # Arka plan gradyanı ekle
        self.set_gradient_background()

        # Ana Layout
        self.main_layout = QVBoxLayout()

        # GridLayout
        self.grid = QGridLayout()

        # Widget'ları ekle
        self.setup_inputs()

        #menü ekleme
        self.toolbar = QToolBar()
        self.toolbar.setMovable(False)

        self.time_lines = QAction(QIcon(os.getcwd()+"\\icons\\features.png"),"Çizelge", self)
        self.toolbar.addAction(self.time_lines)

        self.project_cash_flow_design = QAction(QIcon(os.getcwd()+"\\icons\\project_cash_flow.png"),"Proje Nakit Akışı",self)
        self.toolbar.addAction(self.project_cash_flow_design)

        self.time_lines.triggered.connect(self.showTimeLine)
        self.project_cash_flow_design.triggered.connect(self.openToProjectCashFlow)

        self.independent_calculates = QAction(QIcon(os.getcwd()+"\\icons\\calculate_icon.png"),"Bağımsız Hesaplama",self)
        self.toolbar.addAction(self.independent_calculates)
        self.independent_calculates.triggered.connect(self.showIndependentCalculate)

        # Çizelge için tablo ekle
        self.label = QTableWidget()
        self.label.setStyleSheet("background-color: white; border-radius: 8px;")

        self.result = QLabel()
        self.result.setStyleSheet("background-color: white; border-radius: 20px;")

        self.main_layout.addWidget(self.toolbar)
        self.main_layout.addLayout(self.grid)
        self.main_layout.addWidget(self.label)
        self.main_layout.addWidget(self.result)


        self.setLayout(self.main_layout)

    def set_gradient_background(self):
        palette = QPalette()
        gradient = QLinearGradient(0, 0, 600, 400)
        gradient.setColorAt(0.0, QColor("#6a11cb"))  # Mor
        gradient.setColorAt(1.0, QColor("#2575fc"))  # Mavi
        palette.setBrush(QPalette.Window, QBrush(gradient))
        self.setAutoFillBackground(True)
        self.setPalette(palette)
    def offTheInputs(self):
        if self.invest_ticker.text() == "":
            self.return_input.setReadOnly(False)
            self.return_input.setStyleSheet("""
                QLineEdit {
                    background-color: white;
                    border: 1px solid gray;
                    border-radius: 4px;
                    padding: 2px;
                }
            """)
            self.invest_input.setStyleSheet("""
                            QLineEdit {
                                background-color: white;
                                border: 1px solid gray;
                                border-radius: 4px;
                                padding: 2px;
                            }
                        """)

        else:
            self.return_input.setReadOnly(True)
            self.invest_input.setStyleSheet("""
                QLineEdit {
                    background: qlineargradient(
                        spread:pad,
                        x1:0, y1:0, x2:1, y2:1,
                        stop:0 rgba(255, 255, 255, 255), /* Beyaz */
                        stop:1 rgba(0, 180, 0, 255)     /* Yeşil */
                    );
                    border: 1px solid gray;
                    border-radius: 4px;
                    padding: 2px;
                }
            """)

            self.return_input.setStyleSheet("""
                            QLineEdit {
                                background: qlineargradient(
                                    spread:pad,
                                    x1:0, y1:0, x2:1, y2:1,
                                    stop:0 rgba(255, 255, 255, 255),
                                    stop:1 rgba(200, 180, 180, 255)
                                );
                                border: 1px solid gray;
                                border-radius: 4px;
                                padding: 2px;
                            }
                        """)
    def setup_inputs(self):
        font = QFont("Arial", 10)

        self.real_raito = ""
        self.invest_input_ = ""

        #self.timer = QTimer()
        #self.timer.setInterval(6000)  # 2 saniye (2000 ms)
        #self.timer.setSingleShot(True)

        # Yatırım Etiketi seçimi
        self.grid.addWidget(self.create_label("Yatırım Etiketi"),0,0)
        self.invest_ticker = QLineEdit()

        #self.timer.timeout.connect(self.findTicker)
        self.invest_ticker.textChanged.connect(self.offTheInputs)

        self.grid.addWidget(self.invest_ticker,0,1)

        # Yatırım Başlangıç Tarihi
        self.grid.addWidget(self.create_label("Yatırım Başlangıç Tarihi:"), 1, 0)
        self.start_year = self.create_year_dropdown()
        self.start_month = self.create_month_dropdown()
        self.grid.addWidget(self.start_year, 1, 1)
        self.grid.addWidget(self.start_month, 1, 2)




        # Yatırım Bitiş Tarihi
        self.grid.addWidget(self.create_label("Yatırım Bitiş Tarihi:"), 2, 0)
        self.end_year = self.create_year_dropdown()
        self.end_month = self.create_month_dropdown()
        self.grid.addWidget(self.end_year, 2, 1)
        self.grid.addWidget(self.end_month, 2, 2)

        self.start_month.currentTextChanged.connect(self.calculateInflation)
        self.end_month.currentTextChanged.connect(self.calculateInflation)
        self.start_year.currentTextChanged.connect(self.calculateInflation)
        self.end_year.currentTextChanged.connect(self.calculateInflation)





        # Enflasyon Oranı
        self.grid.addWidget(self.create_label("Enflasyon Oranı % (Hesaplanan):"), 3, 0, 1, 3)
        self.inflation_output = self.create_disabled_input()
        self.grid.addWidget(self.inflation_output, 4, 0, 1, 3)

        # Yatırım Bedeli (Sadece Rakam)
        self.grid.addWidget(self.create_label("Yatırım Bedeli:"), 5, 0, 1, 3)
        self.invest_input = self.create_numeric_input()
        self.grid.addWidget(self.invest_input, 6, 0, 1, 3)

        # Yatırım Getirisi % (Sadece Rakam)
        self.grid.addWidget(self.create_label("Yatırım Getirisi %:"), 7, 0, 1, 3)
        self.return_input = self.create_numeric_input()
        self.grid.addWidget(self.return_input, 8, 0, 1, 3)

        # Hesapla Butonu
        self.calc_button = QPushButton("Çizelgeye Ekle")
        self.calc_button.setStyleSheet("background-color: #32CD32; color: white; border-radius: 8px; padding: 5px;")
        self.calc_button.clicked.connect(self.generate_table)
        self.grid.addWidget(self.calc_button, 9, 0, 1, 2)

        self.clear_button = QPushButton("Çizelgeyi Sıfırla")
        self.clear_button.setStyleSheet("background-color: #32CD32; color: white; border-radius: 8px; padding: 5px;")
        self.clear_button.clicked.connect(self.clearDatas)
        self.grid.addWidget(self.clear_button, 9, 2, 1, 2)

        self.result_button = QPushButton("Çizelgeyi Sonuçlandır")
        self.result_button.setStyleSheet("background-color: #32CD32; color: white; border-radius: 8px; padding: 5px;")
        self.result_button.clicked.connect(self.resultedOut)
        self.grid.addWidget(self.result_button, 9, 4, 1, 2)
    def create_label(self, text):
        label = QLabel(text)
        label.setFont(QFont("Arial", 10))
        label.setStyleSheet("color: white;")
        return label

    def create_year_dropdown(self):
        combo_box = QComboBox()
        combo_box.setStyleSheet("background-color: white; border-radius: 8px;")
        years = [str(year) for year in range(2024, 2004, -1)]
        combo_box.addItems(years)
        return combo_box

    def create_month_dropdown(self):
        combo_box = QComboBox()
        combo_box.setStyleSheet("background-color: white; border-radius: 8px;")
        months = ["Ocak", "Şubat", "Mart", "Nisan", "Mayıs", "Haziran",
                  "Temmuz", "Ağustos", "Eylül", "Ekim", "Kasım", "Aralık"]
        combo_box.addItems(months)
        return combo_box

    def create_disabled_input(self):
        line_edit = QLineEdit()
        line_edit.setReadOnly(True)
        line_edit.setStyleSheet("background-color: #dcdcdc; border-radius: 8px; padding: 5px;")
        return line_edit

    def create_numeric_input(self):
        line_edit = QLineEdit()
        validator = QDoubleValidator(0.0, 1000000000.0, 2)  # Sadece sayı girişi
        line_edit.setValidator(validator)
        line_edit.setStyleSheet("background-color: white; border-radius: 8px; padding: 5px;")
        return line_edit

    def calculateTimesForTable(self):
        start_year = int(self.start_year.currentText())
        start_month = self.start_month.currentIndex() + 1
        end_year = int(self.end_year.currentText())
        end_month = self.end_month.currentIndex() + 1

        # Tarih hesaplaması
        start_date = datetime.date(start_year, start_month, 1)
        end_date = datetime.date(end_year, end_month, 1)

        self.year = abs(end_date.year - start_date.year)
        self.month = abs(start_date.month - end_date.month)
        GradientWindow.year = self.year
        GradientWindow.month = self.month

        if (start_month > end_month):
            self.period = f"{end_date.year - start_date.year} Yıl {end_date.month - start_date.month + 12} Ay"
            GradientWindow.period = self.period
        else:
            self.period = f"{end_date.year - start_date.year} Yıl {end_date.month - start_date.month} Ay"
            GradientWindow.period = self.period

    def generate_table(self):
        self.calculateTimesForTable()
        self.calculateMathematicals()
        self.fillDataFrame()

    def fillDataFrame(self):
        self.alternatives_count += 1
        self.alternatives.loc[self.alternatives_count, 'Alternatifler'] = f"{self.invest_ticker.text()}"
        self.alternatives.loc[self.alternatives_count, 'Periyot'] = self.period
        self.alternatives.loc[self.alternatives_count, 'Yatırılan'] = f"{round(float(self.invest_input.text()),2)}"
        self.alternatives.loc[self.alternatives_count, 'Gelecek Değer'] = f"{round(self.real_profit,2)}"
        self.alternatives.loc[self.alternatives_count, 'Gerçek Kazanç Oranı'] = f"% {round(self.real_raito*100.0,2)}"

        GradientWindow.net_future_value = float(self.alternatives.loc[self.alternatives_count, 'Gelecek Değer'])-float(self.alternatives.loc[self.alternatives_count, 'Yatırılan'])
        GradientWindow.net_present_value = float(self.alternatives.loc[self.alternatives_count,'Yatırılan'])
        self.alternatives.fillna(value=0, inplace=True)

        self.label.setRowCount(len(self.alternatives))
        self.label.setColumnCount(len(self.alternatives.columns))
        self.label.setHorizontalHeaderLabels(self.alternatives.columns)

        # DataFrame verilerini tabloya ekle
        for row_idx, row in self.alternatives.iterrows():
            for col_idx, value in enumerate(row):
                self.label.setItem(row_idx - 1, col_idx, QTableWidgetItem(str(value)))

    def calculateMathematicals(self):
        import economy.functions as ef


        self.real_raito = ef.calculateRealRatio(self.profit_percent / 100.0, self.inflation_ratio)
        self.real_profit = ef.calculateRealProfit(self.real_raito, float(self.invest_input.text()))

        self.result.setText(f"ENFLASYON DEĞERİ   :%{round(self.inflation_ratio * 100.0, 2)}\n"
                            f"GERÇEK KAZANÇ ORANI:%{round(self.real_raito * 100.0, 2)}\n"
                            f"GERÇEK KAZANÇ      : {round(self.real_profit, 2)}\n")

    def clearDatas(self):
        self.alternatives = self.alternatives[[]]
        self.alternatives_count = 0
        self.label.clear()

    def calculateInflation(self):
        import economy.functions as ef

        self.profit_percent = ef.findTicker(self.invest_ticker.text(),
                                            self.start_year.currentText()
                                            , self.start_month.currentText(),
                                            self.end_year.currentText(),
                                              self.end_month.currentText())

        print(self.profit_percent)

        if (self.profit_percent == 'Bulunamadı'):
            self.internet_connect_message_box.exec_()
            self.profit_percent = float(self.return_input.text())




        elif (self.profit_percent == 'Tekrar Deneyin'):
            self.profit_percent = float(self.return_input.text())

        else:
            self.profit_percent = self.profit_percent[0]
            self.return_input.setText(str(self.profit_percent))

        self.inflation_ratio = ef.calculateInflation(self.start_year.currentText()
                                                     ,self.start_month.currentText(),
                                                     self.end_year.currentText(),
                                                     self.end_month.currentText())

        self.inflation_output.setText(f"ENFLASYON DEĞERİ   :%{round(self.inflation_ratio * 100.0, 2)}\n")

    def resultedOut(self):

        resulted_data = self.alternatives.loc[:,'Gelecek Değer'].astype('float64')
        max_index = resulted_data.idxmax()
        result_text = f"En Mantıklı Alternatif:{self.alternatives.loc[max_index, 'Alternatifler']}"
        self.result.setText(result_text)

    def showTimeLine(self):
        self.calculateTimesForTable()
        self.tl =  TimeLineWindow()
        self.tl.show()

    def showIndependentCalculate(self):
        datas = [self.year,self.month,self.real_raito,self.invest_input_]
        self.ic = BlockWorkSpace()
        self.ic.show()

    def openToProjectCashFlow(self):
        self.pcf = ProjectCashFlow()
        self.pcf.show()
#zaman çizgisi oluşturmak için arayüz
class TimeLineWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowShape()
        self.setMouseTracking(True)
        self.live_posses = [1,1]
        self.start_poses = [0,0]
        self.line_coordinates_x = []
        self.line_coordinates_y = []

        self.dialog_state = 'equal'

        self.mean_of_y = 0
        self.nearest_x = 0
        self.nearest_y = 0

        self.current_line = []
        self.current_line_saved = None

        self.period_start = None
        self.period_stop = None

        self.maximum_up_arrow = int(-self.height()/2.5 + self.mean_of_y)
        self.maximum_down_arrow = int(self.width() - self.width() / 5)

        self.mode_menu = QMenu(self)
        self.action1 = QAction("Geometrik Seri", self)
        self.action2 = QAction("Lineer Gradyan", self)
        self.action3 = QAction("Eşit Seri", self)

        self.action1.setIcon(QIcon(os.getcwd()+"\\icons\\exp_increasing.png"))
        self.action2.setIcon(QIcon(os.getcwd() + "\\icons\\linear_increasing.jpg"))
        self.action3.setIcon(QIcon(os.getcwd() + "\\icons\\equal_series.jpg"))

        self.mode_menu.addAction(self.action1)
        self.mode_menu.addAction(self.action2)
        self.mode_menu.addAction(self.action3)

        self.mode_menu.setIcon(QIcon(os.getcwd() + "\\icons\\edit_features.png"))

        self.period_dialog = QInputDialog()
        self.period_dialog.setStyleSheet("border: 4px solid; border-color:green; background-color:white")
        self.period_dialog_state = False


        self.action1.triggered.connect(self.geometricTriggered)
        self.action2.triggered.connect(self.lineerGradientTriggered)
        self.action3.triggered.connect(self.equalSeries)

    def giveFeaturesMenuPeriod(self):
        self.period_dialog_state = True
        number1, ok1 = QInputDialog.getInt(self, "Periyot", "Başlangıç", min=0, max=self.period-1)
        if ok1:
            number2,ok2 = QInputDialog.getInt(self,"Periyot","Bitiş",min=0,max=self.period)

            if ok2:
                self.period_start = number1
                self.period_stop = number2



        self.period_dialog_state = False

    #sonradan eklenen çizgiler
    def paintWithEnterGo(self):
        painter = QPainter(self)
        painter.setPen(QColor(255,255,255))

        if self.live_posses[1] < self.mean_of_y:
            arrow_state_is_up = True
        else:
            arrow_state_is_up = False

        if self.dialog_state == 'equal':
            if self.period_start is not None and self.period_stop is not None:
                for i in range(self.period_start, self.period_stop+1):
                    if arrow_state_is_up:
                        painter.drawLine(self.line_coordinates_x[i],
                                     self.mean_of_y,
                                     self.line_coordinates_x[i],
                                     self.maximum_up_arrow)

                    else:
                        painter.drawLine(self.line_coordinates_x[i],
                                     self.mean_of_y,
                                     self.line_coordinates_x[i],
                                     self.maximum_down_arrow)
        elif self.dialog_state == 'linear':

            coordinates_of_y_up = np.linspace(self.mean_of_y, self.height() / 20, len(range(self.period_start, self.period_stop + 1)))
            coordinates_of_y_up = np.floor(coordinates_of_y_up)
            coordinates_of_y_up = coordinates_of_y_up.astype(np.int16)

            coordinates_of_y_down = np.linspace(self.mean_of_y,self.maximum_down_arrow,len(coordinates_of_y_up))
            coordinates_of_y_down = np.floor(coordinates_of_y_down)
            coordinates_of_y_down = coordinates_of_y_down.astype(np.int16)

            if self.period_start is not None and self.period_stop is not None:
                for i in range(self.period_start, self.period_stop + 1):
                    if arrow_state_is_up:
                        painter.drawLine(self.line_coordinates_x[i],
                                         self.mean_of_y,
                                         self.line_coordinates_x[i],
                                         coordinates_of_y_up[i])



                    else:
                        painter.drawLine(self.line_coordinates_x[i],
                                         self.mean_of_y,
                                         self.line_coordinates_x[i],
                                         coordinates_of_y_down[i])
        elif self.dialog_state == 'geometric':
            coordinates_of_y_up = np.linspace(self.mean_of_y, self.height() / 20,
                                              len(range(self.period_start, self.period_stop + 1)))
            coordinates_of_y_up = np.power(coordinates_of_y_up,3)
            coordinates_of_y_up = (self.height()/20)+(coordinates_of_y_up-min(coordinates_of_y_up))*(1)*(self.mean_of_y-self.height()/20)/(max(coordinates_of_y_up)-min(coordinates_of_y_up))
            coordinates_of_y_up = np.floor(coordinates_of_y_up)
            coordinates_of_y_up = coordinates_of_y_up.astype(np.int16)

            coordinates_of_y_down = np.linspace(self.mean_of_y, self.maximum_down_arrow,
                                                len(range(self.period_start, self.period_stop + 1)))
            coordinates_of_y_down = np.power(coordinates_of_y_down,2)
            coordinates_of_y_down = (coordinates_of_y_down / max(coordinates_of_y_down)) * (self.height() / 20)
            coordinates_of_y_down = np.floor(coordinates_of_y_down)
            coordinates_of_y_down = coordinates_of_y_down.astype(np.int16)

            coordinates_of_y_down = np.floor(coordinates_of_y_down)
            coordinates_of_y_down = coordinates_of_y_down.astype(np.int16)

            if self.period_start is not None and self.period_stop is not None:
                for i in range(self.period_start, self.period_stop + 1):
                    if arrow_state_is_up:
                        painter.drawLine(self.line_coordinates_x[i],
                                         self.mean_of_y,
                                         self.line_coordinates_x[i],
                                         coordinates_of_y_up[i])



                    else:
                        painter.drawLine(self.line_coordinates_x[i],
                                         self.mean_of_y,
                                         self.line_coordinates_x[i],
                                         coordinates_of_y_down[i])
            pass
        else:
            print("Bu hatayı yönet")

        self.current_line = [0, 0, 0, 0]
        self.current_line_saved = False
    def geometricTriggered(self):
        self.giveFeaturesMenuPeriod()
        self.dialog_state = 'geometric'
    def lineerGradientTriggered(self):
        self.giveFeaturesMenuPeriod()
        self.dialog_state = 'linear'
    def equalSeries(self):
        self.giveFeaturesMenuPeriod()
        self.dialog_state = 'equal'



    def setWindowShape(self):
        self.setWindowTitle("Zaman Çizelgesi")
        self.setGeometry(250, 250, 500, 480)
        self.setWindowIcon(QIcon(os.getcwd()+"\\icons\\features.png"))
        self.main_layout = QGridLayout()

        self.f_label = QLabel()
        self.p_label = QLabel()
        self.period_label = QLabel()

        self.p_label.setText("P Değeri")
        self.f_label.setText("F Değeri")
        self.period_label.setText("")

        self.main_layout.addWidget(self.f_label, 2, 0)
        self.main_layout.addWidget(self.p_label, 0, 0)
        self.main_layout.addWidget(self.period_label, 1, 1)

        container = QWidget()
        container.setLayout(self.main_layout)
        self.setCentralWidget(container)

        self.period_label.setText(GradientWindow.period)

    def paintEvent(self, event):
        line_scale = 10
        max_line_length = int(self.width() - self.width() / line_scale)
        line_coordinates_x = int(self.width() / line_scale)
        line_coordinates_y = int(self.height() / 3 + self.height()/9)
        self.mean_of_y = line_coordinates_y
        painter = QPainter(self)
        painter.setRenderHint(QPainter.Antialiasing)
        painter.setPen(Qt.black)
        painter.setBrush(Qt.black)

        gradient = QLinearGradient(0, 0, self.width(), self.height())
        gradient.setColorAt(0.0, QColor(255, 0, 0))
        gradient.setColorAt(1.0, QColor(0, 0, 255))
        painter.setRenderHint(QPainter.Antialiasing)
        painter.fillRect(self.rect(), QBrush(gradient))

        painter.drawLine(
            line_coordinates_x,
            line_coordinates_y,
            max_line_length,
            line_coordinates_y
        )

        painter.drawLine(line_coordinates_x,line_coordinates_y,line_coordinates_x,int(line_coordinates_y+self.height()/2))

        painter.drawLine(line_coordinates_x,int(line_coordinates_y+self.height()/2),
                         line_coordinates_x+10,int(line_coordinates_y+self.height()/2)-10)

        painter.drawLine(line_coordinates_x, int(line_coordinates_y + self.height() / 2),
                         line_coordinates_x - 10, int(line_coordinates_y + self.height() / 2) - 10)



        painter.drawLine(max_line_length,line_coordinates_y , max_line_length,int(-self.height()/2.5 + line_coordinates_y))

        painter.drawLine(max_line_length,
                         int(-self.height()/2.5 + line_coordinates_y),
                         max_line_length-10,
                         int(-self.height() / 2.5 + line_coordinates_y)+10)

        painter.drawLine(max_line_length,
                         int(-self.height() / 2.5 + line_coordinates_y),
                         max_line_length + 10,
                         int(-self.height() / 2.5 + line_coordinates_y) + 10)

        self.f_label.move(max_line_length-10,line_coordinates_y-int(self.height()/5))
        self.p_label.move(line_coordinates_x+10,line_coordinates_y-int(self.height()/5))
        self.period_label.move(int(max_line_length/2),line_coordinates_y-int(self.height()/5))


        self.period = int(GradientWindow.year)*12 + int(GradientWindow.month)


        time_line_positions = int(max_line_length/(self.period+1))
        y_pos1 = line_coordinates_y
        y_pos2 = line_coordinates_y +10
        size = 0
        painter.setPen(QColor(0, 255, 0))

        self.line_coordinates_x = []
        self.line_coordinates_y = []

        for i in range(self.period+1):
            if i != 0 and i != max(range(self.period))+1:
                size += time_line_positions
                painter.drawLine(line_coordinates_x + size, y_pos1, line_coordinates_x + size, y_pos2)
                self.line_coordinates_x.append(line_coordinates_x+size)
                self.line_coordinates_y.append(y_pos2+50)

            elif i == max(range(self.period))+1:
                painter.drawLine(max_line_length,y_pos1 , max_line_length,y_pos2)
                self.line_coordinates_x.append(max_line_length)
                self.line_coordinates_y.append(y_pos2 + 50)

            else:
                size = 0
                painter.drawLine(line_coordinates_x + size, y_pos1, line_coordinates_x + size, y_pos2)
                self.line_coordinates_x.append(line_coordinates_x+size)
                self.line_coordinates_y.append(y_pos2 + 50)


        if self.live_posses != [] and self.current_line_saved is None or self.live_posses != [] and self.current_line_saved is False:
            painter.drawLine(self.live_posses[0],self.mean_of_y,self.live_posses[0],self.live_posses[1])


        else:
            painter.drawLine(self.current_line[0],self.mean_of_y,self.current_line[0],self.current_line[1])
        self.update()



        self.paintWithEnterGo()

    def mouseMoveEvent(self, a0):
        differences_x = [int(abs(x - a0.x())) for x in self.line_coordinates_x]
        nearest_x = differences_x.index(min(differences_x))
        self.live_posses = [self.line_coordinates_x[nearest_x], a0.y()]

        self.update()

    def keyPressEvent(self, a0):
        accesable_list = [Qt.Key_E,Qt.Key_G,Qt.Key_A,16777220,Qt.Key_Backspace,0]
        if a0.key() not in accesable_list:
            print("Bu şu an erişilebilir değil")
            print(a0.key())

        elif a0.key() == 16777220 :
            self.current_line_saved = True
            self.current_line = self.live_posses
            self.mode_menu.exec_(self.mapToGlobal(self.rect().center()))



        elif a0.key() == Qt.Key_Backspace:
            self.current_line_saved = False











    def createArrow(self,index:int,up_or_down:str):
        line_scale = 10
        max_line_length = int(self.width() - self.width() / line_scale)
        line_coordinates_x = int(self.width() / line_scale)
        line_coordinates_y = int(self.height() / 3 + self.height() / 9)
        painter = QPainter(self)
        painter.setRenderHint(QPainter.Antialiasing)
        painter.setPen(Qt.black)
        painter.setBrush(Qt.black)

    def resizeEvent(self, event):
        self.update()
class ProjectCashFlow(QMainWindow):
    SINGLE = "single"
    MULTI = "multi"
    project_state = "multi"
    def __init__(self):
        super().__init__()
        self.setWindow()
        self.create_column_count = 0
        self.load_state = False
        self.load_button_pressed_count = 1
        self.table = ProjectCashTable(int(self.col_len_edit.text()),self.load_state)
        self.main_layout.addWidget(self.table)
    def setWindow(self):
        self.setWindowTitle("Proje Nakit Akışları Düzenleme")
        self.setWindowIcon(QIcon(os.getcwd()+"\\icons\\project_cash_flow.png"))
        self.setGeometry(250,250,700,700)

        central_widget = QWidget()
        self.setCentralWidget(central_widget)


        self.main_layout = QVBoxLayout(central_widget)
        self.setLayout(self.main_layout)

        self.addLabelsForTable()
    def addLabelsForTable(self):

        self.button_load = QPushButton()
        self.button_load.setText("Verileri Yükle")
        self.button_load.setMaximumWidth(int(self.width() / 3))
        self.button_load.setStyleSheet("background-color: rgb(10, 200, 10); color: white;")
        self.button_load.clicked.connect(self.loadPreviousDatas)
        self.main_layout.addWidget(self.button_load)

        self.button = QPushButton()
        self.button.setText("TAMAMLA")
        self.button.setMaximumWidth(int(self.width()/3))
        self.button.clicked.connect(self.resultTable)
        self.button.setStyleSheet("background-color: rgb(10, 200, 10); color: white;")
        self.main_layout.addWidget(self.button)



        self.col_len_edit = QLineEdit()
        self.col_len_edit.setPlaceholderText("YIL SAYISI")
        self.col_len_edit.setValidator(QIntValidator())
        self.col_len_edit.setMaximumWidth(int(self.width()/3))
        self.col_len_edit.setText("1")
        self.col_len_edit.textChanged.connect(self.setColumnLength)
        self.main_layout.addWidget(self.col_len_edit,alignment=Qt.AlignLeft | Qt.AlignTop)

        self.inflation = QLineEdit()
        self.inflation.setPlaceholderText("ENFLASYON ORANI %")
        self.inflation.setValidator(QIntValidator())
        self.inflation.setMaximumWidth(int(self.width() / 3))
        self.inflation.setText("0")
        self.inflation.textChanged.connect(self.setColumnLength)
        self.main_layout.addWidget(self.inflation)

        self.investment_value_edit = QLineEdit()
        self.investment_value_edit.setPlaceholderText("YATIRIM BEDELİ")
        self.investment_value_edit.setValidator(QIntValidator())
        self.investment_value_edit.setMaximumWidth(int(self.width() / 3))
        self.main_layout.addWidget(self.investment_value_edit)
    def setColumnLength(self):
        if self.inflation.text() == "0":
            ProjectCashFlow.project_state = ProjectCashFlow.MULTI

        else:
            ProjectCashFlow.project_state = ProjectCashFlow.SINGLE
            self.col_len_edit.setStyleSheet("background-color: rgb(255, 255, 255); color: black;")

        if self.col_len_edit.text() == "" :
            self.table.columnCountChanged(1,1)

        else:
            self.table.columnCountChanged(1, int(self.col_len_edit.text()))
            self.table.setFlags()

    def paintEvent(self, a0):
        gradient = QLinearGradient(0, 0, self.width(), self.height())
        gradient.setColorAt(0.0, QColor(255, 0, 0))
        gradient.setColorAt(1.0, QColor(0, 0, 255))
        painter = QPainter(self)
        painter.setRenderHint(QPainter.Antialiasing)
        painter.fillRect(self.rect(), QBrush(gradient))
    def controlTexts(self,text:QLineEdit,value1=None,value2=""):
        if text.text() is value1 or text.text() == value2:
            value = 0.0
        else:
            value = float(text.text())

        return value
    def resultTable(self):
        from economy.functions import calculateProjectCashFlow

        self.investment_value = self.controlTexts(self.investment_value_edit)
        self.inflation_ratio = self.controlTexts(self.inflation)

        calculateProjectCashFlow(self.table,self.investment_value,self.inflation_ratio,int(self.col_len_edit.text()))


        #FTH2626
    def loadPreviousDatas(self):

        self.load_button_pressed_count += 1

        if self.load_button_pressed_count == 1:
            self.button_load.setText("Verileri Yükle")
            self.load_state = False
            self.table.setItem(0, 0, QTableWidgetItem(""))
            self.table.setItem(0, 0, QTableWidgetItem(""))
            self.table.setItem(0, 1, QTableWidgetItem(""))
            self.investment_value_edit.setText("")
            self.investment_value_edit.setReadOnly(False)
            self.inflation.setReadOnly(False)
            self.col_len_edit.setReadOnly(False)
            self.investment_value_edit.setPalette(QPalette(QColor(255, 255, 255)))
            self.inflation.setPalette(QPalette(QColor(255, 255, 255)))
            self.col_len_edit.setPalette(QPalette(QColor(255, 255, 255)))

            self.table.setBaseTable()
            self.table.setFlags()

        elif self.load_button_pressed_count == 2:
            self.button_load.setText("Verileri Sil")
            self.load_state = True
            self.table.setColumnCount(1)
            self.table.setItem(0,0,QTableWidgetItem(str(GradientWindow.net_future_value)))
            self.table.setItem(0,1,QTableWidgetItem("0"))

            self.investment_value_edit.setText(str(GradientWindow.net_present_value))
            self.col_len_edit.setText(str(GradientWindow.year))

            self.investment_value_edit.setReadOnly(True)
            self.inflation.setReadOnly(True)
            self.col_len_edit.setReadOnly(True)

            self.investment_value_edit.setPalette(QPalette(QColor(128,128,128)))
            self.inflation.setPalette(QPalette(QColor(128, 128, 128)))
            self.col_len_edit.setPalette(QPalette(QColor(128, 128, 128)))
        else:
            pass

        if self.load_button_pressed_count == 2:
            self.load_button_pressed_count = 0

        print(self.load_button_pressed_count)
class ProjectCashTable(QTableWidget):
    def __init__(self,colunm_len,load_state):
        super().__init__()
        self.colunm_len = colunm_len
        self.load_state = load_state
        self.index_names = ["Gelirler", "Giderler", "Kazanç", "Amortisman", "Vergi Ö.K", "Vergi %", "Vergi",
                            "Vergi S.K", "Nakit Akışı", "Faiz %", "P/F", "Şimdiki Değer", "İndirgenmiş Nakit Akışı"]
        self.selected_indexes = QModelIndex()
        self.selected_row_indexes_list = []
        self.selected_columns_indexes_list = []
        self.setBaseTable()
    def setBaseTable(self):
        self.setRowCount(len(self.index_names))
        self.setColumnCount(self.colunm_len)
        self.setVerticalHeaderLabels(self.index_names)
        self.setFlags()
    def setFlags(self):
        if ProjectCashFlow.project_state == ProjectCashFlow.MULTI:
            for row in range(self.rowCount()):
                for col in range(self.columnCount()):
                    item = QTableWidgetItem("")
                    self.setItem(row, col, item)

                    if row not in [0, 1, 5, 9]:
                        item.setFlags(item.flags() & ~Qt.ItemIsEditable)
                        item.setBackground(QColor(128, 128, 128))

                    else:
                        item.setBackground(QColor(0, 128, 0))

        elif ProjectCashFlow.project_state == ProjectCashFlow.SINGLE:
            for row in range(self.rowCount()):
                for col in range(self.columnCount()):
                    item = QTableWidgetItem("")
                    self.setItem(row, col, item)

                    if row not in [0, 1, 5, 9] and col == 0:
                        item.setFlags(item.flags() & ~Qt.ItemIsEditable)
                        item.setBackground(QColor(128, 128, 128))

                    elif col != 0:
                        item.setFlags(item.flags() & ~Qt.ItemIsEditable)
                        item.setBackground(QColor(128, 128, 128))

                    else:
                        item.setBackground(QColor(0, 128, 0))
        else:
            print("Burada Bir Hata Var")
    def columnCountChanged(self, oldCount, newCount):
        if self.load_state == False:
            self.setColumnCount(newCount)
    def keyPressEvent(self, e):
        if ProjectCashFlow.project_state == ProjectCashFlow.MULTI:
            if (e.key() == 16777220):
                self.selected_indexes = self.selectedIndexes()

                selected_row_indexes_list = []
                selected_columns_indexes_list = []

                for i in range(len(self.selected_indexes)):
                    selected_row_indexes_list.append(self.selected_indexes[i].row())
                    selected_columns_indexes_list.append(self.selected_indexes[i].column())

                self.selected_row_indexes_list = selected_row_indexes_list
                self.selected_columns_indexes_list = selected_columns_indexes_list

                base_item = self.item(self.selected_row_indexes_list[0], self.selected_columns_indexes_list[0])

                if base_item is not None:
                    base_item_text = base_item.text()
                else:
                    base_item_text = ""

                changed_list = [0,1,5,9]
                for i in range(len(self.selected_row_indexes_list)):
                    if i in changed_list:
                        for j in range(len(self.selected_columns_indexes_list)):
                            new_item = QTableWidgetItem(base_item_text)
                            self.setItem(self.selected_row_indexes_list[i], self.selected_columns_indexes_list[j], new_item)
        elif ProjectCashFlow.project_state == ProjectCashFlow.SINGLE:
            pass
        else:
            print("Burada Bir Hata Var")
    def to_dataframe(self):
        data = []
        for row in range(self.rowCount()):
            row_data = []
            for col in range(self.columnCount()):
                item = self.item(row, col)
                if item is not None and item.text() != "":
                    item_text = item.text()
                else:
                    item_text = "0.0"
                row_data.append(float(item_text))
            data.append(row_data)
        df = pd.DataFrame(data)
        df.index = self.index_names
        return df
class BlockWorkSpace(QMainWindow):
    GEOMETRIC = 1
    LINEER_GRAD = 2
    EQUALS = 3
    current_block_name = 0
    def __init__(self, datas=None):
        super().__init__()

        self.setGeometry(200,200,600,600)

        self.current_block_name_text = ""

        self.start_point = None
        self.end_point = None

        self.main_layout = QVBoxLayout()

        self.pop_menu = QMenu()
        self.action_geometric = QAction("Geometric", self)
        self.action_lineer_grad = QAction("Lineer Gradient",self)
        self.action_equal = QAction("Equals", self)

        self.pop_menu.addActions([self.action_geometric,self.action_lineer_grad,self.action_equal])

        self.pop_menu.triggered.connect(self.createBlock)

        self.create_block_button = QPushButton()
        self.create_block_button.setText("BLOK OLUŞTUR")
        self.create_block_button.clicked.connect(self.openBlockMenu)

        self.main_layout.addWidget(self.create_block_button)


        container = QWidget(self)
        container.setLayout(self.main_layout)
        self.setCentralWidget(container)

    def openBlockMenu(self):
        self.pop_menu.popup(self.mapToGlobal(self.pos()))

    def strToBlockId(self,text):
        if text == "Geometric":
            BlockWorkSpace.current_block_name = BlockWorkSpace.GEOMETRIC
        elif text == "Lineer Gradient":
            BlockWorkSpace.current_block_name = BlockWorkSpace.LINEER_GRAD

        elif text == "Equals":
            BlockWorkSpace.current_block_name = BlockWorkSpace.EQUALS

        else:
            BlockWorkSpace.current_block_name = 0

    def createBlock(self,action):
        print(BlockWorkSpace.current_block_name)
        self.current_block_name_text = action.text()
        self.strToBlockId(self.current_block_name_text)

        self.block = BlockManager(BlockWorkSpace.current_block_name).getBlock()
        self.main_layout.addWidget(self.block)


class BlockManager:
    GEOMETRIC = 1
    LINEER_GRAD = 2
    EQUALS = 3
    current_block_name = 0
    def __init__(self, block_name):
        self.block_name = block_name
        BlockManager.current_block_name = self.block_name

    @classmethod
    def getBlock(cls):
       if (cls.current_block_name == BlockManager.GEOMETRIC):
            obj = BlockGeometric()
       elif (cls.current_block_name == BlockManager.LINEER_GRAD):
           obj = BlockLineerGradient()

       elif (cls.current_block_name == BlockManager.EQUALS):
           obj = BlockEquals()
       else:
           obj = None
       return obj

class BlockBase(QFrame):
    def __init__(self):
        super().__init__()
class BlockGeometric(QFrame):
    def __init__(self):
        super().__init__()

        self.main_layout = QGridLayout()

        self.hovered = None

        self.setMouseTracking(True)
        self.connected_flag = False

        self.setStyleSheet("""
            background: qlineargradient(x1:0, y1:0, x2:1, y2:1, stop:0 rgba(255, 255, 240, 255), stop:1 rgba(144, 100, 144, 255));
        """)
        self.setFixedSize(int(self.width()/4),int(self.height()/4))
        self.period_start = QLineEdit()
        self.period_start.setValidator(QIntValidator())
        self.period_stop = QLineEdit()
        self.period_stop.setValidator(QIntValidator())
        self.header = QLineEdit()

        self.period_start_label = QLabel("Periyot Başı:")
        self.period_stop_label = QLabel("Periyot Bitişi:")
        self.header_label = QLabel("Özellik?:")

        self.connected_line_painter = QPainter()

        self.main_layout.addWidget(self.header_label, 0, 0)
        self.main_layout.addWidget(self.period_start_label, 1, 0)
        self.main_layout.addWidget(self.period_stop_label, 2, 0)

        self.main_layout.addWidget(self.header,0,1)
        self.main_layout.addWidget(self.period_start,1,1)
        self.main_layout.addWidget(self.period_stop,2,1)

        self.setLayout(self.main_layout)

        self._drag_position = None

        self.linked_request = False
        self.points = []
        self.start_points = []
        self.current_widget = None

        self.count = 0


    def mousePressEvent(self, a0):

        if a0.button() == Qt.LeftButton:
            self._drag_position = a0.pos()
            self.linked_request = True
            self.count += 1

    def mouseMoveEvent(self, a0):



        self.live_positions = a0.pos()
        if self._drag_position:
            delta = a0.pos() - self._drag_position
            self.move(self.pos() + delta)

    def mouseReleaseEvent(self, a0):

        self._drag_position = None

    def enterEvent(self, a0):
        self.setStyleSheet("""
                        background: qlineargradient(x1:0, y1:0, x2:1, y2:1, stop:0 rgba(255, 255, 240, 150), stop:1 rgba(144, 100, 144, 150));
                    """)
        self.hovered = True
        self.update()

    def leaveEvent(self, a0):

        self.setStyleSheet("""
            background: qlineargradient(x1:0, y1:0, x2:1, y2:1, stop:0 rgba(255, 255, 240, 255), stop:1 rgba(144, 100, 144, 255));
            """)
        self.hovered = False
        self.update()

    def paintEvent(self, a0):

        painter = QPainter(self)
        painter.setRenderHint(QPainter.Antialiasing)

        painter.setBrush(QColor(200, 200, 250))
        painter.drawRect(self.rect())



        if self.hovered and self.hovered is not None:
            pen = QPen(QColor(255, 0, 0), 2)
            painter.setPen(pen)
            painter.setBrush(QColor(255, 100, 100))


            radius = 12
            self.points = [
                self.rect().topLeft(),
                self.rect().topRight(),
                self.rect().bottomLeft(),
                self.rect().bottomRight(),
            ]
            for point in self.points:

                painter.drawEllipse(QRectF(point.x() - radius, point.y() - radius, 2 * radius, 2 * radius))
class BlockLineerGradient(QFrame):
    def __init__(self):
        super().__init__()

        self.main_layout = QGridLayout()

        self.hovered = None

        self.setMouseTracking(True)
        self.connected_flag = False

        self.setStyleSheet("""
            background: qlineargradient(x1:0, y1:0, x2:1, y2:1, stop:0 rgba(255, 255, 240, 255), stop:1 rgba(144, 50, 144, 255));
        """)
        self.setFixedSize(int(self.width()/4),int(self.height()/4))
        self.period_start = QLineEdit()
        self.period_start.setValidator(QIntValidator())
        self.period_stop = QLineEdit()
        self.period_stop.setValidator(QIntValidator())
        self.header = QLineEdit()

        self.period_start_label = QLabel("Periyot Başı:")
        self.period_stop_label = QLabel("Periyot Bitişi:")
        self.header_label = QLabel("Özellik?:")

        self.connected_line_painter = QPainter()

        self.main_layout.addWidget(self.header_label, 0, 0)
        self.main_layout.addWidget(self.period_start_label, 1, 0)
        self.main_layout.addWidget(self.period_stop_label, 2, 0)

        self.main_layout.addWidget(self.header,0,1)
        self.main_layout.addWidget(self.period_start,1,1)
        self.main_layout.addWidget(self.period_stop,2,1)

        self.setLayout(self.main_layout)

        self._drag_position = None

        self.linked_request = False
        self.points = []
        self.start_points = []
        self.current_widget = None

        self.count = 0


    def mousePressEvent(self, a0):

        if a0.button() == Qt.LeftButton:
            self._drag_position = a0.pos()
            self.linked_request = True
            self.count += 1

    def mouseMoveEvent(self, a0):



        self.live_positions = a0.pos()
        if self._drag_position:
            delta = a0.pos() - self._drag_position
            self.move(self.pos() + delta)

    def mouseReleaseEvent(self, a0):

        self._drag_position = None

    def enterEvent(self, a0):
        self.setStyleSheet("""
                        background: qlineargradient(x1:0, y1:0, x2:1, y2:1, stop:0 rgba(255, 255, 240, 150), stop:1 rgba(144, 100, 144, 150));
                    """)
        self.hovered = True
        self.update()

    def leaveEvent(self, a0):

        self.setStyleSheet("""
            background: qlineargradient(x1:0, y1:0, x2:1, y2:1, stop:0 rgba(255, 255, 240, 255), stop:1 rgba(144, 100, 144, 255));
            """)
        self.hovered = False
        self.update()

    def paintEvent(self, a0):

        painter = QPainter(self)
        painter.setRenderHint(QPainter.Antialiasing)

        painter.setBrush(QColor(200, 200, 250))
        painter.drawRect(self.rect())



        if self.hovered and self.hovered is not None:
            pen = QPen(QColor(255, 0, 0), 2)
            painter.setPen(pen)
            painter.setBrush(QColor(255, 100, 100))


            radius = 12
            self.points = [
                self.rect().topLeft(),
                self.rect().topRight(),
                self.rect().bottomLeft(),
                self.rect().bottomRight(),
            ]
            for point in self.points:

                painter.drawEllipse(QRectF(point.x() - radius, point.y() - radius, 2 * radius, 2 * radius))
class BlockEquals(QFrame):
    def __init__(self):
        super().__init__()

        self.main_layout = QGridLayout()

        self.hovered = None

        self.setMouseTracking(True)
        self.connected_flag = False

        self.setStyleSheet("""
            background: qlineargradient(x1:0, y1:0, x2:1, y2:1, stop:0 rgba(255, 255, 240, 255), stop:1 rgba(255, 100, 255, 255));
        """)
        self.setFixedSize(int(self.width()/4),int(self.height()/4))
        self.period_start = QLineEdit()
        self.period_start.setValidator(QIntValidator())
        self.period_stop = QLineEdit()
        self.period_stop.setValidator(QIntValidator())
        self.header = QLineEdit()

        self.period_start_label = QLabel("Periyot Başı:")
        self.period_stop_label = QLabel("Periyot Bitişi:")
        self.header_label = QLabel("Özellik?:")

        self.connected_line_painter = QPainter()

        self.main_layout.addWidget(self.header_label, 0, 0)
        self.main_layout.addWidget(self.period_start_label, 1, 0)
        self.main_layout.addWidget(self.period_stop_label, 2, 0)

        self.main_layout.addWidget(self.header,0,1)
        self.main_layout.addWidget(self.period_start,1,1)
        self.main_layout.addWidget(self.period_stop,2,1)

        self.setLayout(self.main_layout)

        self._drag_position = None

        self.linked_request = False
        self.points = []
        self.start_points = []
        self.current_widget = None

        self.count = 0


    def mousePressEvent(self, a0):

        if a0.button() == Qt.LeftButton:
            self._drag_position = a0.pos()
            self.linked_request = True
            self.count += 1

    def mouseMoveEvent(self, a0):



        self.live_positions = a0.pos()
        if self._drag_position:
            delta = a0.pos() - self._drag_position
            self.move(self.pos() + delta)

    def mouseReleaseEvent(self, a0):

        self._drag_position = None

    def enterEvent(self, a0):
        self.setStyleSheet("""
                        background: qlineargradient(x1:0, y1:0, x2:1, y2:1, stop:0 rgba(255, 255, 240, 150), stop:1 rgba(144, 100, 144, 150));
                    """)
        self.hovered = True
        self.update()

    def leaveEvent(self, a0):

        self.setStyleSheet("""
            background: qlineargradient(x1:0, y1:0, x2:1, y2:1, stop:0 rgba(255, 255, 240, 255), stop:1 rgba(144, 100, 144, 255));
            """)
        self.hovered = False
        self.update()

    def paintEvent(self, a0):

        painter = QPainter(self)
        painter.setRenderHint(QPainter.Antialiasing)

        painter.setBrush(QColor(200, 200, 250))
        painter.drawRect(self.rect())



        if self.hovered and self.hovered is not None:
            pen = QPen(QColor(255, 0, 0), 2)
            painter.setPen(pen)
            painter.setBrush(QColor(255, 100, 100))


            radius = 12
            self.points = [
                self.rect().topLeft(),
                self.rect().topRight(),
                self.rect().bottomLeft(),
                self.rect().bottomRight(),
            ]
            for point in self.points:

                painter.drawEllipse(QRectF(point.x() - radius, point.y() - radius, 2 * radius, 2 * radius))

















if __name__ == '__main__':
    app = QApplication(sys.argv)
    window = GradientWindow()
    window.show()
    sys.exit(app.exec_())

