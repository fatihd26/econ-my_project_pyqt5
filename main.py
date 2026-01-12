#%%
from PyQt5.QtWidgets import QApplication
from economy.gui2 import GradientWindow
import sys
app = QApplication(sys.argv)
window = GradientWindow()
window.show()
sys.exit(app.exec_())



