import tkinter as tk
from tkinter import ttk
from tkinter import messagebox  
import math
import pyodbc

def get_connection():
    conn = pyodbc.connect(
        "Driver={SQL Server};"
        r"Server=localhost\SQLEXPRESS;" 
        "Database=formuladb;"
        "Trusted_Connection=yes;"
    )
    return conn

input_entries = {}

def update_formulas(event):
    subject = subject_menu.get()

    try:
        conn = get_connection()
        cursor = conn.cursor()

        cursor.execute("""
        SELECT FormulaName
        FROM FormulaMaster
        WHERE Subject = ?
        """, (subject,))

        formulas = [row[0] for row in cursor.fetchall()]

        formula_menu['values'] = formulas
        formula_menu.set('')

        conn.close()

    except Exception as e:
        messagebox.showerror("Database Error", str(e))

    clear_inputs()


def filter_formulas(event):
    subject = subject_menu.get()

    search_text = formula_menu.get().strip()

    if not subject:
        messagebox.showwarning("Warning", "Please select a subject first!")
        formula_menu.set('')
        return

    if event.keysym in ("BackSpace", "Left", "Right", "Up", "Down"):
        return

    try:
        conn = get_connection()
        cursor = conn.cursor()

        cursor.execute("""
        SELECT FormulaName
        FROM FormulaMaster
        WHERE Subject = ? AND FormulaName like ?
        """, (subject, f"%{search_text}%"))

        formulas = [row[0] for row in cursor.fetchall()]
        conn.close()

        formula_menu['values'] = formulas
  
        formula_menu.event_generate('<Down>')

    except Exception as e:
        messagebox.showerror("Database Error", str(e))
   

def show_inputs(event):
    global input_entries

    clear_inputs()

    formula = formula_menu.get()

    if not formula: 
        return 

    try:
        conn = get_connection()
        cursor = conn.cursor()

        cursor.execute("""
        SELECT InputFields, FormulaExpression
        FROM FormulaMaster
        WHERE FormulaName = ?
        """, (formula,))

        row = cursor.fetchone()
        conn.close()

        if row:
            fields = row[0].split(",")
            expression = row[1] 

            formula_lbl = tk.Label(
                input_frame,
                text=f"Actual Formula: {expression}",
                bg="#34495e",
                fg="#1abc9c",
                font=("Arial", 11, "bold")
            )
            formula_lbl.pack(pady=5)

            for field in fields:
                field = field.strip()

                lbl = tk.Label(
                    input_frame,
                    text=f"Enter {field}:",
                    bg="#34495e",
                    fg="white",
                    font=("Arial",10,"bold")
                )
                lbl.pack(pady=2)

                ent = ttk.Entry(input_frame, width=20)
                ent.pack(pady=2)

                input_entries[field] = ent

    except Exception as e:
        messagebox.showerror("Database Error", str(e))


def clear_inputs():
    global input_entries
    for widget in input_frame.winfo_children():
        if widget != calc_btn:
            widget.pack_forget()
    input_entries = {}


def calculate():
    formula = formula_menu.get()
    subject = subject_menu.get()

    if not formula:
        messagebox.showerror("Error","Select Formula")
        return

    try:
        values = {
            k: float(v.get())
            for k,v in input_entries.items()
        }
    except ValueError:
        messagebox.showerror("Error", "Enter valid numeric values")
        return

    try:
        conn = get_connection()
        cursor = conn.cursor()

        cursor.execute("""
        SELECT FormulaExpression
        FROM FormulaMaster
        WHERE FormulaName = ?
        """,(formula,))

        row = cursor.fetchone()

        if not row:
            messagebox.showerror("Error", "Formula not found")
            return

        expression = row[0]
        conn.close()

        result = eval(
            expression,
            {
                "__builtins__": None,
                "pi": math.pi,
                "sqrt": math.sqrt,
                "sin": math.sin,
                "cos": math.cos,
                "tan": math.tan,
                "log": math.log
            },
            values
        )

        final_result = round(result,2)
        inputs_str = ", ".join([f"{k}:{v}" for k,v in values.items()])
        
        conn = get_connection()
        cursor = conn.cursor()

        cursor.execute("""
        INSERT into History (Subject, Formula, Inputs, Result)
        VALUES (?,?,?,?)
        """, (subject, formula, inputs_str, str(final_result)))

        conn.commit()
        conn.close()

        tree.insert('', 0, values=(subject, formula, inputs_str, final_result))
        messagebox.showinfo("Result", f"Answer = {final_result}")

    except Exception as e:
        messagebox.showerror("Calculation Error", str(e))


def load_history_from_db():
    for item in tree.get_children():
        tree.delete(item)
        
    try:
        conn = get_connection()
        cursor = conn.cursor()

        cursor.execute("""
        SELECT Subject, Formula, Inputs, Result
        FROM History
        ORDER BY ID Desc
        """)

        rows = cursor.fetchall()
        conn.close()

        for row in rows:
            tree.insert('', tk.END, values=(row[0], row[1], row[2], row[3]))
                
    except Exception as e:
        print(f"Error loading history: {e}")


def clear_all_history():
    if messagebox.askyesno("Confirm", "Do you really want to clear all history logs?"):
        try:
            conn = get_connection()
            cursor = conn.cursor()
            cursor.execute("DELETE FROM History")
            conn.commit()
            conn.close()
            
            for item in tree.get_children():
                tree.delete(item)
        except Exception as e:
            messagebox.showerror("Database Error", str(e))


root = tk.Tk()
root.title("Edu Calc")
root.geometry("650x650")
root.minsize(650,450)
root.resizable(True, True)  
root.configure(bg="#1f3142")


style = ttk.Style()
style.theme_use('clam')

style.configure('TLabel', background="#212B4D", foreground='#ffffff', font=('Arial', 10))
style.configure('TButton', background='#3498db', foreground='white', font=('Arial', 10, 'bold'), borderwidth=0)
style.map('TButton', background=[('active', '#2980b9')])
style.configure('Heading.TLabel', font=('Helvetica', 22, 'bold'), foreground='#ecf0f1', background='#1f3142')


header = ttk.Label(root, text="Formula Calculator", style='Heading.TLabel')
header.pack(pady=20)


select_frame = tk.LabelFrame(root, text=" 1. Choose Topic ", font=("Arial", 10, "bold"), bg="#34495e", fg="#1abc9c", bd=2, relief="groove", padx=15, pady=15)
select_frame.pack(fill="x", padx=25, pady=10)


tk.Label(select_frame, text="Subject:", bg="#34495e", fg="white", font=("Arial", 10, "bold")).grid(row=0, column=0, padx=10, pady=5, sticky="w")
subject_menu = ttk.Combobox(select_frame, values=["Maths", "Physics"], state="readonly", width=18)
subject_menu.grid(row=0, column=1, padx=10, pady=5)
subject_menu.bind("<<ComboboxSelected>>", update_formulas)


tk.Label(select_frame, text="Formula:", bg="#34495e", fg="white", font=("Arial", 10, "bold")).grid(row=0, column=2, padx=10, pady=5, sticky="w")
formula_menu = ttk.Combobox(select_frame, width=22) 
formula_menu.grid(row=0, column=3, padx=10, pady=5)

formula_menu.insert(0, "Search Formula Here...")
formula_menu.bind("<<ComboboxSelected>>", show_inputs)
formula_menu.bind("<KeyRelease>", filter_formulas)


input_frame = tk.LabelFrame(root, text=" 2. Inputs & Action ", font=("Arial", 10, "bold"), bg="#34495e", fg="#1abc9c", bd=2, relief="groove", padx=15, pady=10)
input_frame.pack(fill="x", padx=25, pady=5)

calc_btn = ttk.Button(input_frame, text="CALCULATE NOW", width=20, command=calculate)
calc_btn.pack(pady=5, side="bottom")


history_frame = tk.LabelFrame(root, text=" 3. Smart Study Log History ", font=("Arial", 10, "bold"), bg="#34495e", fg="#1abc9c", bd=2, relief="groove", padx=15, pady=10)
history_frame.pack(fill="both", expand=True, padx=25, pady=5)

columns = ('subject', 'formula', 'inputs', 'result')
tree = ttk.Treeview(history_frame, columns=columns, show='headings', height=5)

tree.heading('subject', text='Subject')
tree.heading('formula', text='Formula Name')
tree.heading('inputs', text='User Inputs')
tree.heading('result', text='Calculated Result')

tree.column('subject', width=80, anchor="center")
tree.column('formula', width=130, anchor="w")
tree.column('inputs', width=180, anchor="center")
tree.column('result', width=100, anchor="center")
tree.pack(fill="both", expand=True, pady=5)


clear_btn = ttk.Button(history_frame, text="Clear All Logs", command=clear_all_history)
clear_btn.pack(pady=5)

load_history_from_db()

root.mainloop()