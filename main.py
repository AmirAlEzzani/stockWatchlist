import sys
from PySide6.QtCore import Qt
from PySide6.QtWidgets import QApplication, QLabel, QWidget, QPushButton, QGridLayout, QLineEdit, QSizePolicy
import yfinance as yf
import matplotlib.pyplot as plt
from matplotlib.backends.backend_qtagg import FigureCanvasQTAgg as FigureCanvas
from matplotlib.figure import Figure
import pandas as pd

class Window(QWidget):
    def __init__(self):
        super().__init__()
        layout = QGridLayout()
        layout.setContentsMargins(5, 5, 500, 400)
        layout.setSpacing(10)
        self.setWindowTitle("Stock Watchlist")
        self.setLayout(layout)
        ticker_label = QLabel("Ticker")
        layout.addWidget(ticker_label, 0, 0)

        percent_change_label = QLabel("Change")
        layout.addWidget(percent_change_label, 0, 1)
        layout.setAlignment(Qt.AlignCenter)
        graph_label = QLabel("Graph")
        layout.addWidget(graph_label, 0, 2)

        with open("portfolio.csv", 'r') as f:
            index = 1
            ''' 
                "1d": 1 day
                "5d": Last 5 days
                "1mo": Last 1 month
                "3mo": Last 3 months
                "6mo": Last 6 months
                "1y": 1 year
                "2y": 2 years
                "5y": 5 years
                "10y": 10 years
                "ytd": Year-to-date
                "max": All available historical data 
            '''
            time_period='3mo'
            for i in f.readlines():
                input = i.split(',')
                ticker = input[0]
                if '.' in ticker:
                    ticker = ticker.replace('.', '-')
                imported_ticker = QLabel(ticker)
                layout.addWidget(imported_ticker, index, 0)
                
                ticker_data = yf.Ticker(ticker)
                data = yf.download(ticker, period=time_period, interval="1d")

                #fixes dataframe layout issues (i dont know how but it does)
                if isinstance(data.columns, pd.MultiIndex):
                    data.columns = data.columns.get_level_values(1)
                data = data.reset_index()
                                
                dates = list(data['Date'])
                close = list(data.iloc[:, 1])
                #gets percent change of stock subtracting previous close price by todays close price and dividing by previous multiply by 100
                previous_close = close[0]
                current_price = close[-1]


                percent_change = ((current_price - previous_close) / previous_close) * 100
                percent_change = round(percent_change, 2)
                imported_percent_change = QLabel(str(percent_change)  + "%")
                if percent_change < 0:
                    imported_percent_change.setStyleSheet("""
                        color: #F00;
                    """)
                else:
                    imported_percent_change.setStyleSheet("""
                        color: #0F0;
                    """)
                layout.addWidget(imported_percent_change, index, 1)
                index+=1


                #CHART STUFF


                fig = Figure(figsize=(1,3.25))
                ax = fig.add_subplot(111)
                ax.axes.get_xaxis().set_visible(False)
                ax.axes.get_yaxis().set_visible(False)
                ax.axes.spines['top'].set_visible(False)
                ax.axes.spines['left'].set_visible(False)
                ax.axes.spines['right'].set_visible(False)
                ax.axes.spines['bottom'].set_visible(False)
                canvas = FigureCanvas(fig)
                canvas.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Expanding)
                fig.tight_layout()
                layout.addWidget(canvas)
                ax.set_facecolor('#101010') 
                fig.set_facecolor('#101010') 
                if percent_change < 0:
                    ax.plot(dates, close, color='#F00')
                else:
                    ax.plot(dates, close, color='#0F0')
                
                plt.show()
                


app = QApplication(sys.argv)

app.setStyleSheet("""
    QWidget {
        background-color: "#101010";
        color: "white";
        font-family: "Trebuchet MS";
        font-size: 24px;
    }
""")

window = Window()
window.show()
sys.exit(app.exec())