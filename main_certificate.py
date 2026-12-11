from logic_certificate import *

def main():
    application = QApplication([])
    window = LogicCertificate()
    window.show()
    application.exec()

if __name__ == "__main__":
    main()