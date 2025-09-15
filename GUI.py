"""
Weidian Scraper GUI

This module provides a graphical user interface for scraping product data from Weidian links.
Users can input multiple Weidian product URLs, and the scraper will process them and export the results to an Excel file.

Dependencies:
- customtkinter
- tkinter
- threading
- weidian_Scraper (main function)

Usage:
1. Enter one or more Weidian product links (one per line).
2. Click 'Submit' to start scraping.
3. The GUI will show a loading popup while processing.
4. On completion, a success or error message will be displayed.
"""

import customtkinter as ctk
from tkinter import messagebox
from threading import Thread
from weidian_Scraper import main  # Make sure this function exists in weidian_scraper.py


def process_links(links, loading_popup):
    """
    Processes the provided Weidian links using the main scraper function.
    Shows a success or error message upon completion.

    Args:
        links (list): List of Weidian product URLs.
        loading_popup: The loading popup window to be destroyed after processing.
    """
    try:
        main(links)
        loading_popup.destroy()
        messagebox.showinfo("Success", "Links have been processed.")
    except Exception as e:
        loading_popup.destroy()
        messagebox.showerror("Error", f"An error occurred: {e}")


def submit_links():
    """
    Retrieves links from the text box, validates input, and starts the scraping process in a separate thread.
    Displays a loading popup during processing.
    """
    links_text = text_box.get("1.0", "end").strip()
    links = [link.strip() for link in links_text.splitlines() if link.strip()]
    if not links:
        messagebox.showwarning("Input Error", "Please enter at least one link.")
        return

    # Loading popup
    loading_popup = ctk.CTkToplevel(root)
    loading_popup.title("Loading")
    loading_popup.geometry("250x80")
    loading_popup.resizable(False, False)
    ctk.CTkLabel(loading_popup, text="Processing, please wait...").pack(pady=20)
    loading_popup.grab_set()
    loading_popup.update()

    # Run scraper in separate thread
    thread = Thread(target=process_links, args=(links, loading_popup))
    thread.start()


# Set appearance mode & theme (optional)
ctk.set_appearance_mode("System")  # "Light", "Dark", "System"
ctk.set_default_color_theme("blue")  # "blue", "dark-blue", "green"

# Root window
root = ctk.CTk()
root.title("Weidian Scraper GUI")
root.geometry("500x400")

label = ctk.CTkLabel(root, text="Enter Weidian links (one per line):", font=("Arial", 14))
label.pack(padx=10, pady=(10, 0))

text_box = ctk.CTkTextbox(root, height=200, width=400)  # CTkTextbox instead of tk.Text
text_box.pack(padx=10, pady=10)

submit_button = ctk.CTkButton(root, text="Submit", command=submit_links)
submit_button.pack(padx=10, pady=(0, 10))

root.mainloop()
