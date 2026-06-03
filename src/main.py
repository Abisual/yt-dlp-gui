import customtkinter as ctk
from gui import YtDlpGUI


def main():
    ctk.set_appearance_mode("dark")

    root = ctk.CTk()
    app = YtDlpGUI(root)
    root.mainloop()


if __name__ == "__main__":
    main()
