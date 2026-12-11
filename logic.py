from re import *
from PyQt6.QtWidgets import *
from PyQt6.QtCore import QDate
from csv import *
from personal_information import *
from datetime import datetime
DATE_FORMAT = "MM/dd/yyyy"

class Logic(QMainWindow, Ui_MainWindow):
    def __init__(self):
        super().__init__()
        self.next_id = 1
        self.setupUi(self)
        self.setWindowTitle("Add new staff members")

        with open("style.qss") as file:
            self.setStyleSheet(file.read())

        self.button_save.clicked.connect(lambda: self.save())

        ##here I'm transforming the date to be seeing like a calendar to help the user interface
        self.hire_edit_date.setCalendarPopup(True)
        self.hire_edit_date.setDisplayFormat(DATE_FORMAT)
        self.birth_date_edit.setCalendarPopup(True)
        self.birth_date_edit.setDisplayFormat(DATE_FORMAT)
        self.clear_dates()

    def clear_dates(self):
        """
        This method it is helping me to take the current date by default
        as the date the user will see. Instead, to take just any date randomly.
        """

        self.hire_edit_date.setDate(QDate.currentDate())
        self.birth_date_edit.setDate(QDate.currentDate())


    def save(self):
        """
        This method help to save the information of all employees.
        It checks first of all if a case like last and first name are fill
        porperlly if not it will return an error as some information is missing.
        It also checks if the value enter is email by checking if it contains a specific character
        like @ and by transform also some value on date value
        """
        employee_id = self.next_id
        self.next_id += 1

        # Here I'm creating every variable at once as a required.
        last_first_name = self.first_laste_name_edit.text().strip()
        sex = self.sex_combo_box.currentText()
        hire_date = self.hire_edit_date.text().strip()
        phone_number = self.phone_number_edit.text().strip()
        email = self.email_edit.text().strip()
        birth_date = self.birth_date_edit.text().strip()
        address = self.address.text().strip()
        state = self.state_combo_box.currentText()
        city = self.city.text().strip()
        save_date = datetime.now()


        if not all([last_first_name, sex, hire_date, phone_number]):
            self.member_id.setText("Some information is missing")
            return

        #here I'm checking if the email by checking if there is any space, contain @ or .
        if not fullmatch(r"[^@\s]+@[^@\s]+\.[^@\s]+", email):
            self.member_id.setText("Please enter a valid email")
            return

        #here I want to check if the user enter a veritable date or just a letter

         # Append to the csv file (relative path)
        with open("personal_information.csv", "a", newline="") as f:
            writer(f).writerow([employee_id, last_first_name,
                            sex, hire_date,
                            phone_number,
                            email,birth_date,address,state,
                                city, save_date
                                ])
        # Clear everything and reset focus
        self.first_laste_name_edit.setText("")
        self.sex_combo_box.setText("")
        self.hire_edit_date.setText("")
        self.phone_number_edit.setText("")
        self.email_edit.setText("")
        self.address_edit.setText("")

