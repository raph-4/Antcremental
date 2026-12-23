from PyQt5.QtWidgets import *
from PyQt5.QtGui import * 
from PyQt5.QtCore import * 
import json
import sys

class Upgrade(QPushButton):
    def __init__(self, name, price, cps):
        super().__init__()
        self.name = name
        self.setText(self.name)
        self.price = price
        self.cps = cps
        self.level = 0

class ClickerGame(QMainWindow):
    def __init__(self):
        super().__init__()

        self.setWindowTitle("Antcremental")
        self.setMinimumSize(700, 700)

        self.upgrades = [("Humile", 0, 0.1), ("Camponotus", 15, 1), ("Aquilonia", 200, 10), ("Atratulus", 3000, 100), ("Pharaonis", 40000, 1000)]
        self.buttons = []
        
        self.score = 0
        self.cps = 0

        main_menu = self.menuBar()

        file_menu = main_menu.addMenu("File")

        save_action = QAction("Save", self) 
        save_action.setShortcut("Ctrl+S")
        file_menu.addAction(save_action)
        
        save_action.triggered.connect(self.save_game)

        self.timer = QTimer()
        self.timer.setInterval(1000)
        self.timer.timeout.connect(self.on_timeout)
        self.timer.start()        

        self.save_timer = QTimer()
        self.save_timer.setInterval(10000)
        self.save_timer.timeout.connect(self.save_game)
        self.save_timer.start()

        self.leftBox = QWidget()
        self.leftBox_layout = QVBoxLayout()
        self.score_label = QLabel(str(self.score))
        self.cps_label = QLabel(str(self.cps))

        self.score_label.setFont(QFont('Arial', 20))
        self.cps_label.setFont(QFont('Arial', 15))


        self.leftBox_layout.addWidget(self.score_label)
        self.leftBox_layout.addWidget(self.cps_label)
        self.leftBox_layout.addStretch()
        self.leftBox.setLayout(self.leftBox_layout)

        self.rightBox = QWidget()
        self.rightBox_layout = QVBoxLayout()

        for name, price, cps in self.upgrades:
            button = Upgrade(name, price, cps)
            self.buttons.append(button)
            self.rightBox_layout.addWidget(button)
            
        
            button.clicked.connect(lambda _, u = button: self.on_click(u))


        self.rightBox.setLayout(self.rightBox_layout)

        layout = QHBoxLayout()
        layout.addWidget(self.leftBox, 4)
        layout.addWidget(self.rightBox, 1)

        self.load_game()
        self.update_display()
        
        w = QWidget()
        w.setLayout(layout)
        self.setCentralWidget(w)

    def on_click(self, upgrade):
        if self.score >= upgrade.price:
            self.score -= upgrade.price
            if upgrade.price == 0:
                upgrade.price += 1
                
            else:
                upgrade.price *= 1.5
                upgrade.price = round(upgrade.price, 1)
                
            
            upgrade.level += 1

            self.cps += upgrade.cps

            if upgrade.level % 10 == 0:
                current_cps = upgrade.level * upgrade.cps
                upgrade.cps *= 5
                self.cps += (current_cps * 4)
            
            
            self.update_display()

        
    def update_display(self):
        self.score_label.setText(f"Score: {self.score:.1f}")
        self.cps_label.setText(f"CPS: {self.cps:.1f}")
        for button in self.buttons:
            button.setText(f"{button.name} \n Price: {button.price} \n Level: {button.level} \n cps: {button.cps}")
            if button.price > self.score:
                button.setEnabled(False)
            else:
                button.setEnabled(True)

    def on_timeout(self):
        self.score += self.cps
        self.score = round(self.score, 1)
        self.update_display()

    def save_game(self):
        game_data = {"Score": self.score, "CPS": self.cps}

        for button in self.buttons:
            game_data[button.name] = button.price, button.level, button.cps

        
        with open("GameData.json", "w") as f:
            json.dump(game_data, f, indent= 4)
            

    def load_game(self):
        try:
            with open("GameData.json", "r") as f:
                loaded_data = json.load(f)
                self.score = loaded_data["Score"]
                self.cps = loaded_data["CPS"]

                for button in self.buttons:
                    if button.name in loaded_data:
                        button.price, button.level, button.cps = loaded_data[button.name]
            
        except FileNotFoundError:
            pass

    def closeEvent(self, event):
        self.save_game()
        

if __name__ =="__main__":
    app = QApplication(sys.argv)
    window = ClickerGame()
    window.show()
    sys.exit(app.exec_())