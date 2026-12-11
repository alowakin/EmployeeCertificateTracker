import csv

from PyQt6.QtWidgets import *
from PyQt6.QtGui import *
from PyQt6.QtCore import *

from certificate import *


# ---------------------------------------------------------------
# Files (they are in the same folder as this Python file)
# ---------------------------------------------------------------
PERSONAL_FILE = "personal_information.csv"

# here i'm creating a variable that will help me store the path of the certificate files as I did with VBA in Excel

CERTIFICATE_FILE = "certificates.csv"

# Column names in personal_information.csv
COL_NAME = "First and last name"
COL_ID = "ID"
COL_HIRE_DATE = "Hire Date"
COL_EMAIL = "Email"
COL_BIRTH_DATE = "Birth Date"
COL_ADDRESS = "Address"
COL_CITY = "City"

# Columns of certificates.csv
CERTIFICATE_HEADER = ["ID", "First and Last Name", "Issue Date", "Expiration Date", "Certificate"]


POS_NAME = 1
POS_ISSUE = 2
POS_EXPIRATION = 3
POS_CERTIFICATE = 4

DATE_FORMAT = "MM/dd/yyyy"
MAX_CERTIFICATES = 20


class LogicCertificate(QMainWindow, Ui_MainWindow):

    def __init__(self):
        super().__init__()
        self.setupUi(self)
        self.setWindowTitle("Add new certificate")
        with open("style.qss") as file:
            self.setStyleSheet(file.read())

        # here i', searching information about the person in my csv files
        self.people = {}

        # As I create in the QT designer a list view here it will help me hold all the information
        #in this list view and I can double-click it to delete, update information.
        self.certificates = []

        # The list at the bottom of the window
        self.list_model = QStandardItemModel()
        self.listView.setModel(self.list_model)
        self.listView.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)

        # The two date boxes
        self.issue_date_edit.setCalendarPopup(True)
        self.issue_date_edit.setDisplayFormat(DATE_FORMAT)
        self.expiration_date_edit.setCalendarPopup(True)
        self.expiration_date_edit.setDisplayFormat(DATE_FORMAT)
        self.clear_dates()

        self.load_names()

        # Connect the buttons
        self.add_button.clicked.connect(self.add)
        self.validate_button.clicked.connect(self.save)
        self.search_button.clicked.connect(self.search)
        self.update_button.clicked.connect(self.update_certificate)
        self.listView.doubleClicked.connect(self.delete_line)

    # -----------------------------------------------------------
    # Small helpers
    # -----------------------------------------------------------
    def clear_dates(self):
        """
        This method it is helping me to take the current date by default
        as the date the user will see. Instead, to take just any date randomly.
        """
        self.issue_date_edit.setDate(QDate.currentDate())
        self.expiration_date_edit.setDate(QDate.currentDate())

    def text_to_date(self, text):
        """
        Since in Excel the date type can be modified once the data is entry
        Here I'm converting the date type to be the right date type
        For example if the
        :param text: date "M/d/yyyy"
        it will return
        :return: date like "MM/dd/yyyy"
        """
        # Excel sometimes saves 01/05/2026 as 1/5/2026, so we try both
        date = QDate.fromString(text, "MM/dd/yyyy")
        if not date.isValid():
            date = QDate.fromString(text, "M/d/yyyy")
        return date

    def read_certificate_file(self):
        """
        I used AI to write a part of this code
        And what it did is to read the information in my list view (QT designer)
        directly in the certificates files.
        :return:
        """
        rows = []
        try:
            with open(CERTIFICATE_FILE, newline="", encoding="utf-8-sig") as file:
                reader = csv.reader(file)
                for row in reader:
                    rows.append(row)
        except FileNotFoundError:
            pass   # the file does not exist yet, so there is nothing to read
        return rows   # rows[0] is the header


    # Load the information in my list view
    def load_names(self):
        """
        This  method help me file all the name that exist in the personal_information.csv
        in the First and last name on the certificate gui interface.
        :return:
        """
        try:
            file = open(PERSONAL_FILE, newline="", encoding="utf-8-sig")
        except FileNotFoundError:
            QMessageBox.warning(self, "File missing", "I can't find personal_information.csv")
            return

        with file:
            reader = csv.DictReader(file)

            if COL_NAME not in reader.fieldnames:
                QMessageBox.warning(self, "Column missing",
                                    "There is no column '" + COL_NAME + "' in personal_information.csv")
                return

            for row in reader:
                name = row[COL_NAME].strip()
                if name != "":
                    self.people[name] = row
                    self.firts_last_name_combo_box.addItem(name)

    # The add button

    def add(self):
        """
        Here the goal is to define what is the button add is doing.
        So by clicking in the add button it will add those information in the list view
        and help save it temporally until the user click validate.
        :argument: names, certificate/documents type, issue date and expiration date
        :return: saved in the list view.
        """
        name = self.firts_last_name_combo_box.currentText()

        if name == "":
            QMessageBox.warning(self, "Missing", "Information missing")
            return

        if len(self.certificates) == MAX_CERTIFICATES:
            QMessageBox.warning(self, "Too many", "Too many certificates (max 20)")
            return

        person = self.people.get(name)
        if person is None:
            QMessageBox.warning(self, "Not found", name + " was not found")
            return

        issue_date = self.issue_date_edit.date().toString(DATE_FORMAT)
        expiration_date = self.expiration_date_edit.date().toString(DATE_FORMAT)
        certificate_type = self.certificatecombo_box.currentText()

        # Same order as CERTIFICATE_HEADER
        new_certificate = [
            person.get(COL_ID, ""),
            name,
            issue_date,
            expiration_date,
            certificate_type
        ]
        self.certificates.append(new_certificate)

        # Display it in the list
        text = name + "   |   " + certificate_type + "   |   Issue: " + issue_date + "   |   Expires: " + expiration_date

        # Display it in the list
        self.list_model.appendRow(QStandardItem(text))
        self.clear_dates()


    # Double-click on a line = delete it.

    def delete_line(self, index):
        """
        here the goal is to help the user to delete some o the line in the
        list view if he thinks it is the right choice for him.
        :param index: double-click in any index of the list view it will show a QMessage box
        :return:
        """
        answer = QMessageBox.question(self, "Delete", "Would you like to delete ?")
        if answer == QMessageBox.StandardButton.Yes:
            line = index.row()
            self.list_model.removeRow(line)
            self.certificates.pop(line)

    # The validate button
    def save(self):
        """
        Here I'm saving all the certificates from the list into the file certificates.csv.

        - if the list is empty, it will show a message and stop running immediately.
        - a QMessage box that will ask the user if they want to save or not.
        - if the file does not exist yet, it will write the column titles first and then store the information.
        - it will add each certificate as a new line at the end of the file by respecting the number of certificate the list view can hold.
        - then it will empty the list and show a message when the save is done.
        - if the file is open in Excel, show a message to close it because it can not write on it directly.
        """
        if len(self.certificates) == 0:
            QMessageBox.warning(self, "Empty", "Information need to add, please insert information")
            return

        answer = QMessageBox.question(self, "Save", "Would you like to save this information ?")
        if answer != QMessageBox.StandardButton.Yes:
            return

        # Check if the file already exists (if not, we must write the titles)
        try:
            open(CERTIFICATE_FILE, "r").close()
            file_exists = True
        except FileNotFoundError:
            file_exists = False

        try:
            with open(CERTIFICATE_FILE, "a", newline="", encoding="utf-8") as file:
                writer = csv.writer(file)
                if not file_exists:
                    writer.writerow(CERTIFICATE_HEADER)   # first time: write the titles
                for certificate in self.certificates:
                    writer.writerow(certificate)
        except PermissionError:
            QMessageBox.warning(self, "Error", "Close certificates.csv in Excel and try again")
            return

        # Empty the list
        self.certificates = []
        self.list_model.clear()
        QMessageBox.information(self, "Saved", "Information saved with success")


    # The search button
    def search(self):
        """
        The goal here is to find a certificate in the file certificates.csv.
        - it will take the name and the certificate type chosen by the user as it is unique with those variable.
        - and look at each line of the file to find the same name and type.
        - then if it is found, show the issue date and the expiration date
          in the date boxes.
        - if it is not found, show a message.
        - then give a hand to the user to modify it and update it
        :return:
        """
        name = self.firts_last_name_combo_box.currentText()
        certificate_type = self.certificatecombo_box.currentText()

        rows = self.read_certificate_file()

        for row in rows[1:]:   # [1:] = we skip the header
            if row[POS_NAME] == name and row[POS_CERTIFICATE] == certificate_type:
                self.issue_date_edit.setDate(self.text_to_date(row[POS_ISSUE]))
                self.expiration_date_edit.setDate(self.text_to_date(row[POS_EXPIRATION]))
                return   # found, we stop here

        QMessageBox.information(self, "Not found",
                                "No matching entry found for " + name + " and " + certificate_type)


    # The update button
    def update_certificate(self):
        """
        Here it is supposed that the user save the wrong information and want to update
        So it allow to change the dates of a certificate that is already in certificates.csv.

        - take the name and the certificate type chosen by the user.
        - find the line with the same name and type in the file.
        - replace the old dates with the new dates from the date boxes.
        - write the whole file again with the new dates.
        - if no line is found, show a message.
        - if the file is open in Excel, show a message to close it.
        """
        name = self.firts_last_name_combo_box.currentText()
        certificate_type = self.certificatecombo_box.currentText()

        rows = self.read_certificate_file()
        found = False

        for row in rows[1:]:
            if row[POS_NAME] == name and row[POS_CERTIFICATE] == certificate_type:
                row[POS_ISSUE] = self.issue_date_edit.date().toString(DATE_FORMAT)
                row[POS_EXPIRATION] = self.expiration_date_edit.date().toString(DATE_FORMAT)
                found = True
                break

        if not found:
            QMessageBox.information(self, "Not found",
                                    "No matching entry found for " + name + " and " + certificate_type)
            return

        # Write the whole file again with the new dates
        try:
            with open(CERTIFICATE_FILE, "w", newline="", encoding="utf-8") as file:
                writer = csv.writer(file)
                writer.writerows(rows)
        except PermissionError:
            QMessageBox.warning(self, "Error", "Close certificates.csv in Excel and try again")
            return

        QMessageBox.information(self, "Updated", "Your update was saved with success")
        self.clear_dates()