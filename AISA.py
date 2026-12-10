# AI Summary Assistant (AISA)

# TERMINAL: pip install google-genai
# TERMINAL: pip install PyPDF2
# TERMINAL: pip install python-docx

# GUI
import os
import tkinter as tk
from tkinter import filedialog, messagebox, ttk

# Gemini API
# TERMINAL: pip install google-genai
from google import genai

# Time for API request
import time

# PDF processing
# TERMINAL: pip install PyPDF2
from PyPDF2 import PdfReader

# DOCX processing
# TERMINAL: pip install python-docx
from docx import Document

# Document reader functions
# TXT reader
def read_txt(filepath):
    with open(filepath,"r", encoding="utf-8") as file:
        return file.read()

# PDF reader
def read_pdf(filepath):
    reader = PdfReader(filepath)
    text = ""
    for page in reader.pages:
        text += page.extract_text()
    return text

# DOCX reader
def read_docx(filepath):
    doc = Document(filepath)
    text = ""
    for paragraph in doc.paragraphs:
        text += paragraph.text + "\n"
    return text

# Document loader
def extract_document_text(filepath):
    extension = filepath.lower()

    if extension.endswith(".txt"):
        return read_txt(filepath)
    elif extension.endswith(".pdf"):
        return read_pdf(filepath)
    elif extension.endswith(".docx"):
        return read_docx(filepath)
    else:
        raise ValueError("Unsupported file format.")

# Create prompt builder
def build_prompt(mode, length, study_guide, action_items, document_text):
    if mode == "Educational":
        prompt = f"""
        You are an educational study assistant. 
        Analyze the uploaded material.
        Return an output of straight text with no formatting.
        SUMMARY 
        Create a {length.lower()} length summary. 
        KEY CONCEPTS 
        List important concepts. 
        DEFINITIONS
        List important definitions. 
        """

        if study_guide:
            prompt += """
            STUDY GUIDE
            Create 10 study questions and answers."""

    else:
        prompt = f"""
        You are a business analyst. 
        Analyze the uploaded document.
        Return an output of straight text with no formatting.
        EXECUTIVE SUMMARY 
        Create a {length.lower()} length summary. 
        KEY POINTS 
        List important points. 
        DECISIONS 
        List decisions made. 
        RESPONSIBILITIES
        List responsibilities including who is responsible for each.      
        """

        if action_items:
            prompt += """
            ACTION ITEMS 
            Extract all action items and tasks. 
            """

    prompt += f"""
    DOCUMENT: 
    {document_text}
    """
    return prompt

# Send prompt to Gemini
def send_to_gemini(client, model_name, prompt):
    max_retries = 4

    for attempt in range(max_retries):
        try:
            response = client.models.generate_content(model=model_name, contents=prompt)
            return response.text

        except Exception as e:
            if "503" in str(e):
                wait_time = 5 * (attempt + 1)
                print(f"Server is busy. Retrying in {wait_time} seconds...")
                time.sleep(wait_time)

            else:
                raise

    raise Exception("Gemini service is unavailable after multiple retries.")

# Create the GUI for the AI Summary Assistant (AISA)
class AISA:
    SUPPORTED_EXTENSIONS = {".txt", ".docx", ".pdf"}

    def __init__(self, root):
        self.root = root
        self.root.title("AISA")
        self.root.geometry("980x720")
        
        # API configuration
        self.api_key = ""
        self.client = None
        self.selected_model = tk.StringVar(value="gemini-3.8-flash")

        # Variables connected to GUI widgets
        self.file_path = tk.StringVar()
        self.analysis_mode = tk.StringVar(value = "Educational")
        self.include_study_guide = tk.BooleanVar(value = True)
        self.include_action_items = tk.BooleanVar(value = False)
        self.summary_length = tk.StringVar(value = "Medium")
        self.status_message = tk.StringVar(value = "Select a document to begin.")

        self.configure_styles()
        self.create_widgets()
        self.update_mode_options()

        # Run exit confirmation if the user clicks the window close button
        self.root.protocol("WM_DELETE_WINDOW", self.exit_application)

    # Configure styles used by the ttk widgets
    def configure_styles(self):
        style = ttk.Style()
        try:
            style.theme_use("clam")
        except tk.TclError:
            pass

        style.configure("Title.TLabel", font=("Arial",20,"bold"))
        style.configure("Subtitle.TLabel", font=("Arial", 10))
        style.configure("Generate.TButton", font=("Arial", 11, "bold"), padding=(12,7))
        style.configure("Action.TButton", padding=(12, 7))
        style.configure("Status.TLabel", padding=(8, 5))

    # Create and position all interface widgets
    def create_widgets(self):
        # Allow the window to expand
        self.root.columnconfigure(0,weight=1)
        self.root.rowconfigure(0,weight=1)

        # Main application frame
        main_frame = ttk.Frame(self.root, padding="16")
        main_frame.grid(row=0, column=0, sticky="nsew")
        main_frame.columnconfigure(0, weight=1)
        main_frame.rowconfigure(4, weight=1)

        # Header
        header_frame = ttk.Frame(main_frame)
        header_frame.grid(row=0, column=0, sticky="ew", pady=(0,12))
        header_frame.columnconfigure(0, weight=1)

        title_label = ttk.Label(header_frame,text="AISA",style="Title.TLabel",anchor="center")
        title_label.grid(row=0, column=0, sticky="ew")

        subtitle_label = ttk.Label(header_frame,text="AI Summary Assistant for educational or business summaries"
                                   ,style="Subtitle.TLabel",anchor="center")
        subtitle_label.grid(row=1, column=0, sticky="ew", pady=(4,0))

        # Document selection
        document_frame = ttk.LabelFrame(main_frame, text = "Document Selection", padding = 12)
        document_frame.grid(row=1, column=0, sticky="ew", pady=(0,10))
        document_frame.columnconfigure(1, weight=1)

        document_label = ttk.Label(document_frame,text="Select Document")
        document_label.grid(row=0, column=0, sticky="w", padx=(0,8))

        self.file_entry = ttk.Entry(document_frame,textvariable=self.file_path,state="readonly")
        self.file_entry.grid(row=0, column=1, sticky="ew", padx=(0,8))

        self.browse_button = ttk.Button(document_frame,text="Browse",command=self.browse_file)
        self.browse_button.grid(row=0, column=2)

        # Options area
        options_frame = ttk.Frame(main_frame)
        options_frame.grid(row=2, column=0, sticky="ew", pady=(0,10))

        options_frame.columnconfigure(0, weight=1, uniform="options")
        options_frame.columnconfigure(1, weight=1, uniform="options")
        options_frame.columnconfigure(2, weight=1, uniform="options")

        # Analysis mode selection
        mode_frame = ttk.LabelFrame(options_frame,text="Analysis Mode",padding=12)
        mode_frame.grid(row=0, column=0, sticky="nsew", pady=(0,5))

        educational_radio = ttk.Radiobutton(mode_frame,text="Educational Mode",variable=self.analysis_mode,
                                            value="Educational",command=self.update_mode_options)
        educational_radio.grid(row=1, column=0, sticky="w", pady=3)

        business_radio = ttk.Radiobutton(mode_frame, text="Business Mode", variable=self.analysis_mode,
                                            value="Business", command=self.update_mode_options)
        business_radio.grid(row=2, column=0, sticky="w", pady=3)

        # Additional options selection
        additional_frame = ttk.LabelFrame(options_frame,text="Additional Options",
                                          padding=12)
        additional_frame.grid(row=0, column=1, sticky="nsew", padx=5)

        self.study_guide_checkbutton = ttk.Checkbutton(additional_frame,text="Study Guide",variable=self.include_study_guide)
        self.study_guide_checkbutton.grid(row=1, column=0, sticky="w", pady=3)

        self.action_items_checkbutton = ttk.Checkbutton(additional_frame,text="Action Items",variable=self.include_action_items)
        self.action_items_checkbutton.grid(row=2, column=0, sticky="w", pady=3)

        # Summary length section
        length_frame = ttk.LabelFrame(options_frame,text="Summary Length",padding=12)
        length_frame.grid(row=0, column=2, sticky="nsew", padx=(5,0))
        length_frame.columnconfigure(0, weight=1)

        length_label = ttk.Label(length_frame,text="Detail level:")
        length_label.grid(row=1, column=0, sticky="w", pady=(0,5))

        self.length_combobox = ttk.Combobox(length_frame,textvariable=self.summary_length,values=("Short","Medium","Detailed"),state="readonly")
        self.length_combobox.grid(row=2, column=0, sticky="ew")
        self.length_combobox.current(1)

        # Generate button
        generate_frame = ttk.Frame(main_frame)
        generate_frame.grid(row=3, column=0, sticky="ew", pady=(0,10))
        generate_frame.columnconfigure(0, weight=1)

        self.generate_button = ttk.Button(generate_frame,text="Generate Summary",command=self.generate_summary,style="Generate.TButton")
        self.generate_button.grid(row=0, column=0)

        # Results area
        results_frame = ttk.LabelFrame(main_frame,text="Results",padding=10)
        results_frame.grid(row=4, column=0, sticky="nsew", pady=(0,10))
        results_frame.columnconfigure(0, weight=1)
        results_frame.rowconfigure(1, weight=1)

        results_label = ttk.Label(results_frame,text="Summary Output")
        results_label.grid(row=0, column=0, sticky="w", pady=(0,6))

        text_frame = ttk.Frame(results_frame)
        text_frame.grid(row=1, column=0, sticky="nsew")
        text_frame.columnconfigure(0, weight=1)
        text_frame.rowconfigure(0, weight=1)

        self.results_text = tk.Text(text_frame,wrap="word",font=("Arial",10),padx=10,pady=10,undo=True)
        self.results_text.grid(row=0, column=0, sticky="nsew")

        results_scrollbar = ttk.Scrollbar(text_frame,orient="vertical",command=self.results_text.yview)
        results_scrollbar.grid(row=0, column=1, sticky="ns")

        self.results_text.configure(yscrollcommand=results_scrollbar.set)
        self.show_welcome_message()

        # Bottom buttons and status
        bottom_frame = ttk.Frame(main_frame)
        bottom_frame.grid(row=5, column=0, sticky="ew")
        bottom_frame.columnconfigure(0, weight=1)

        status_label = ttk.Label(bottom_frame,textvariable=self.status_message,style="Status.TLabel", relief="sunken",anchor="w")
        status_label.grid(row=0, column=0, sticky="ew", padx=(0,12))

        self.settings_button = ttk.Button(bottom_frame, text="Settings", command=self.open_settings, style="Action.TButton")
        self.settings_button.grid(row=0, column=1, padx=4)

        self.clear_button = ttk.Button(bottom_frame,text="Clear Results",command=self.clear_results,style="Action.TButton")
        self.clear_button.grid(row=0, column=2, padx=4)

        self.save_button = ttk.Button(bottom_frame,text="Save Results",command=self.save_results,style="Action.TButton")
        self.save_button.grid(row=0, column=3, padx=4)

        self.exit_button = ttk.Button(bottom_frame,text="Exit",command=self.exit_application,style="Action.TButton")
        self.exit_button.grid(row=0, column=4, padx=(4,0))

    # Display instructions when the program opens
    def show_welcome_message(self):
        welcome_message = (
            "Welcome to AISA, your AI Summary Assistant.\n\n"
            "1. Select a TXT, DOCX, or PDF document.\n"
            "2. Choose Educational Mode or Business Mode.\n"
            "3. Select the desired additional option.\n"
            "4. Choose the summary length.\n"
            "5. Click Generate Summary.\n\n"
            "Note: Load times can take 5-10 minutes or longer for large files. Please be patient when generating a summary."
        )
        self.replace_results(welcome_message)

    #Replace all content in the results text widget
    def replace_results(self,content):
        self.results_text.delete("1.0", tk.END)
        self.results_text.insert("1.0", content)
        self.results_text.see("1.0")

    # Enable the correct additional option based on the selected mode
    # Educational = Study Guide, Business = Action Items
    def update_mode_options(self):
        selected_mode = self.analysis_mode.get()
        if selected_mode == "Educational":
            self.study_guide_checkbutton.configure(state="normal")
            self.action_items_checkbutton.configure(state="disabled")
            self.include_study_guide.set(True)
            self.include_action_items.set(False)
        else:
            self.study_guide_checkbutton.configure(state="disabled")
            self.action_items_checkbutton.configure(state="normal")
            self.include_study_guide.set(False)
            self.include_action_items.set(True)

        self.status_message.set(f"{selected_mode} Mode selected.")

    # Open a file dialog so the user can select a document
    def browse_file(self):
        selected_file = filedialog.askopenfilename(title="Select a document",
                                                   filetypes=(
                                                       ("supported documents",
                                                        "*.txt *.docx *.pdf"),
                                                       ("Text files", "*.txt"),
                                                       ("Word documents", "*.docx"),
                                                       ("PDF documents", "*.pdf"),
                                                       ("All files", "*.*")))

        # The user closed the file dialog without selecting a file
        if not selected_file:
            self.status_message.set("File selection cancelled.")
            return

        file_extension = os.path.splitext(selected_file)[1].lower()

        if file_extension not in self.SUPPORTED_EXTENSIONS:
            messagebox.showerror("Unsupported File Type", "Please select a TXT, DOCX, or PDF document.")
            self.status_message.set("Unsupported file type selected.")
            return

        self.file_path.set(selected_file)
        file_name = os.path.basename(selected_file)
        self.status_message.set(f"Selected: {file_name}")
        messagebox.showinfo("File Selected", f"The document {file_name} was selected successfully")

    # Validate user selections and display output
    def generate_summary(self):
        # Validate file selection
        selected_file = self.file_path.get().strip()

        if not selected_file:
            messagebox.showwarning("No File Selected", "Please select a document before generating a summary.")
            self.status_message.set("Cannot generate a summary because no document was selected.")
            return

        if not os.path.exists(selected_file):
            messagebox.showwarning("File Not Found", "The selected document could not be found.\n"
                                                     "Please select the document again.")
            self.file_path.set("")
            self.status_message.set("The selected document could not be found.")
            return

        # Validate API
        if self.client is None:
            messagebox.showwarning(
                "API Key Required",
                "Please configure your Gemini API key "
                "through Settings.")
            self.open_settings()
            return
        
    # Get user selections
        mode = self.analysis_mode.get()
        length = self.summary_length.get()
        include_study_guide = self.include_study_guide.get()
        include_action_items = self.include_action_items.get()
        file_name = os.path.basename(selected_file)

        try:
            # Read document
            self.status_message.set("Reading document...")
            self.root.update()

            document_text = extract_document_text(selected_file)

            # Prevent extremely large documents
            MAX_CHARS = 50000

            if len(document_text) > MAX_CHARS:
                document_text = (document_text[:MAX_CHARS] + "\n\n[DOCUMENT TRUNCATED]")

            # Build prompt
            self.status_message.set("Building prompt...")
            self.root.update()

            prompt = build_prompt(mode=mode,length=length, study_guide=include_study_guide,
                                  action_items=include_action_items,document_text=document_text)

            # Send to Gemini
            self.status_message.set("Generating summary...")
            self.root.update()

            ai_result = send_to_gemini(self.client, self.selected_model.get(),prompt)

            # Format output
            output = (
                "AISA PROTOTYPE OUTPUT\n"
                + ("=" * 70)
                + f"\nDocument: {file_name}"
                + f"\nMode: {mode}"
                + f"\nSummary Length: {length}\n"
                + ("=" * 70)
                + "\n\n"
                + ai_result
            )

            # Diplay Result
            self.replace_results(output)
            self.status_message.set("Summary generated successfully.")

            messagebox.showinfo("Summary Generated", "The summary was generated successfully.")

        except Exception as e:
            self.status_message.set("Processing failed.")

            messagebox.showerror("Processing Error", f"An error occurred:\n\n{str(e)}")

    # Save the current results as a text file
    def save_results(self):
        results = self.results_text.get("1.0", tk.END).strip()

        if not results:
            messagebox.showwarning("No Results", "There are no results to save.")

            self.status_message.set("Nothing was saved because the results area is empty.")
            return

        save_path = filedialog.asksaveasfilename(title="Save Summary Results",defaultextension=".txt",
                                                 filetypes=(("Text files","*.txt"),("All files","*.*")),
                                                 initialfile="AISA_Summary.txt",)

        if not save_path:
            self.status_message.set("Save operation cancelled.")
            return

        try:
            with open(save_path, "w", encoding="utf-8") as output_file:
                output_file.write(results)

        except OSError as error:
            messagebox.showerror("Error", f"The results could not be saved.\n\nDetails: {error}")
            self.status_message.set("An error occured while saving the results.")
            return

        self.status_message.set(f"Results saved as: {os.path.basename(save_path)}")
        messagebox.showinfo("Results Saved", f"The results were saved successfully to:\n {save_path}.")

    # Clear the results display after receiving confirmation
    def clear_results(self):
        response = messagebox.askyesno("Clear Results", "Are you sure?")
        if response:
            self.results_text.delete("1.0", tk.END)
            self.status_message.set("Results cleared.")

    # Close the program after receiving confirmation
    def exit_application(self):
        response = messagebox.askyesno("Exit AISA", "Are you sure?")
        if response:
            self.root.destroy()

    # Create Settings dialog
    def open_settings(self):
        settings = tk.Toplevel(self.root)
        settings.title("AISA Settings")
        settings.geometry("500x300")
        settings.resizable(False,False)

        ttk.label(settings, text="Gemini API Key:").pack(anchor="w", padx=15, pady=(15,5))
        
        api_entry = ttk.Entry(settings, width=60, show="*")
        api_entry.pack(fill="x", padx=15)
        if self.api_key: 
            api_entry.insert(0, self.api_key)

        ttk.Label(settings, text="Model:").pack(anchor="w", padx=15, pady=(15,5))

        models = [
            "gemini-3.8-flash",
            "gemini-3.8-pro"]
        model_combo = ttk.Combobox(settings, values=models, textvariable=self.selected_model,state="readonly")
        model_combo.pack(fill="x", padx=15)

    # Create connection test
    def test_connection():
        key= api_entry.get().strip()

        if not key:
            messagebox.showwarning("Missing Key", "Enter an API key first.")
            return

        try:
            test_client = genai.Client(api_key=key)
            response = (rest_client.models.generate_content(model=model_combo.get(), contents="Respond with OK"))

            if response.text:
                messagebox.showinfo("Connection Successful", "Gemini responded correctly.")

        except Exception as error:
            messagebox.showerror("Connection Failed", str(error))

    
    def save_settings():
        key = api_entry.get().strip()

        if not key:
            messagebox.showerror("Missing Key", "Please enter a Gemini API key.")
            return

        try:
            self.api_key = key
            self.client = genai.Client(api_key=key)
            self.status_message.set("AI settings updated.")
            messagebox.showinfo("Settings Saved","Settings saved successfully.")
            settings.destroy()

        except Exception as error:
            messagebox.showerror("Configuration Error",str(error))

    button_frame = ttk.Frame(settings)
    button_frame.pack(pady=20)
    ttk.Button(button_frame,text="Test Connection",command=test_connection).grid(row=0,column=0,padx=5)
    ttk.Button(button_frame,text="Save",command=save_settings).grid(row=0,column=1,padx=5)

# Create application window and start event loop
def main():
    root = tk.Tk()
    AISA(root)
    root.mainloop()

if __name__ == "__main__":
    main()
