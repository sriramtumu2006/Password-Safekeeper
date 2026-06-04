import sys
import os
import time
import json
import hashlib
from cryptography.fernet import Fernet
from PIL import Image
try:
    import customtkinter as ctk
except ImportError:
    import subprocess
    subprocess.check_call([sys.executable, "-m", "pip", "install", "customtkinter"])
    import customtkinter as ctk
import tkinter as tk
from tkinter import messagebox
ctk.set_appearance_mode("dark")
ctk.set_default_color_theme("blue")
script_dir = os.path.dirname(os.path.abspath(__file__))
background_image_path = os.path.join(script_dir, 'pm5.png') 
background_image_path_2 = os.path.join(script_dir, 'pm2.jpg')
def hash_master_key(master_key):
    return hashlib.sha256(master_key.encode()).hexdigest()
def sanitize_username(username):
    return "".join(c for c in username if c.isalnum()).lower()
def get_user_master_path(username):
    return os.path.join(script_dir, f"master_{sanitize_username(username)}.json")
def get_user_passwords_path(username):
    return os.path.join(script_dir, f"passwords_{sanitize_username(username)}.json")
def get_user_fernet_path(username):
    return os.path.join(script_dir, f"fernet_{sanitize_username(username)}.key")
def migrate_legacy_files():
    legacy_master = os.path.join(script_dir, 'master.key')
    legacy_passwords = os.path.join(script_dir, 'passwords.json')
    legacy_fernet = os.path.join(script_dir, 'fernet.key')
    if os.path.exists(legacy_master):
        with open(legacy_master, "r") as file:
            content = file.read().strip()
        if content:
            admin_master_data = {
                "username": "admin",
                "master_key_hash": content if len(content) == 64 else hash_master_key(content)
            }
            with open(os.path.join(script_dir, 'master_admin.json'), "w") as file:
                json.dump(admin_master_data, file, indent=4)
            if os.path.exists(legacy_passwords):
                try:
                    os.rename(legacy_passwords, os.path.join(script_dir, 'passwords_admin.json'))
                except Exception:
                    pass
            if os.path.exists(legacy_fernet):
                try:
                    os.rename(legacy_fernet, os.path.join(script_dir, 'fernet_admin.key'))
                except Exception:
                    pass
        try:
            os.remove(legacy_master)
        except Exception:
            pass
def save_user_login(username, master_key):
    hashed_key = hash_master_key(master_key)
    data = {
        "username": username.strip(),
        "master_key_hash": hashed_key
    }
    with open(get_user_master_path(username), "w") as file:
        json.dump(data, file, indent=4)
def load_user_login(username):
    path = get_user_master_path(username)
    if os.path.exists(path):
        with open(path, "r") as file:
            try:
                data = json.load(file)
                if isinstance(data, dict) and "username" in data and "master_key_hash" in data:
                    return data
            except json.JSONDecodeError:
                pass
    return None
def verify_user_login(input_username, input_master_key):
    login_data = load_user_login(input_username)
    if login_data:
        stored_user = login_data["username"].strip().lower()
        stored_hash = login_data["master_key_hash"]
        return (input_username.strip().lower() == stored_user) and (stored_hash == hash_master_key(input_master_key))
    return False
def load_user_fernet_key(username):
    path = get_user_fernet_path(username)
    if not os.path.exists(path):
        key = Fernet.generate_key()
        with open(path, "wb") as file:
            file.write(key)
    with open(path, "rb") as file:
        return file.read()
def any_user_exists():
    for filename in os.listdir(script_dir):
        if filename.startswith("master_") and filename.endswith(".json"):
            return True
    return False
def center_window(window, width, height):
    window.update_idletasks()
    screen_width = window.winfo_screenwidth()
    screen_height = window.winfo_screenheight()
    x = (screen_width // 2) - (width // 2)
    y = (screen_height // 2) - (height // 2)
    window.geometry(f"{width}x{height}+{x}+{y}")
def open_setmkey(logged_in_username=None, app_instance=None):
    setmkey = ctk.CTkToplevel()
    setmkey.title("Change Credentials")
    center_window(setmkey, 460, 440)                                                            
    setmkey.resizable(False, False)
    setmkey.grab_set()
    setmkey.focus_force()
    lbl_title = ctk.CTkLabel(
        setmkey, 
        text="Change Login Credentials", 
        font=ctk.CTkFont(family="Helvetica", size=18, weight="bold"), 
        text_color="#00ffd2"
    )
    lbl_title.pack(pady=(20, 15))
    container_old = ctk.CTkFrame(setmkey, fg_color="transparent")
    container_old.pack(pady=6)
    entry_old_key = ctk.CTkEntry(container_old, placeholder_text="Current Master Key...", show="*", width=290, height=38)
    entry_old_key.pack(side="left", padx=(0, 5))
    def toggle_old_key():
        if entry_old_key.cget("show") == "*":
            entry_old_key.configure(show="")
            btn_show_old.configure(text="🙈")
        else:
            entry_old_key.configure(show="*")
            btn_show_old.configure(text="👁️")
    btn_show_old = ctk.CTkButton(
        container_old, 
        text="👁️", 
        width=38, 
        height=38, 
        fg_color="#1f3647", 
        hover_color="#2a4b63",
        command=toggle_old_key
    )
    btn_show_old.pack(side="left")
    entry_new_user = ctk.CTkEntry(setmkey, placeholder_text="New Username...", width=340, height=38)
    entry_new_user.pack(pady=6)
    current_username = logged_in_username if logged_in_username else ""
    if current_username:
        entry_new_user.insert(0, current_username)
    container_new = ctk.CTkFrame(setmkey, fg_color="transparent")
    container_new.pack(pady=6)
    entry_new_key = ctk.CTkEntry(container_new, placeholder_text="New Master Key...", show="*", width=290, height=38)
    entry_new_key.pack(side="left", padx=(0, 5))
    def toggle_new_key():
        if entry_new_key.cget("show") == "*":
            entry_new_key.configure(show="")
            btn_show_new.configure(text="🙈")
        else:
            entry_new_key.configure(show="*")
            btn_show_new.configure(text="👁️")
    btn_show_new = ctk.CTkButton(
        container_new, 
        text="👁️", 
        width=38, 
        height=38, 
        fg_color="#1f3647", 
        hover_color="#2a4b63",
        command=toggle_new_key
    )
    btn_show_new.pack(side="left")
    container_reenter = ctk.CTkFrame(setmkey, fg_color="transparent")
    container_reenter.pack(pady=6)
    entry_reenter_key = ctk.CTkEntry(container_reenter, placeholder_text="Re-enter New Master Key...", show="*", width=290, height=38)
    entry_reenter_key.pack(side="left", padx=(0, 5))
    def toggle_reenter_key():
        if entry_reenter_key.cget("show") == "*":
            entry_reenter_key.configure(show="")
            btn_show_reenter.configure(text="🙈")
        else:
            entry_reenter_key.configure(show="*")
            btn_show_reenter.configure(text="👁️")
    btn_show_reenter = ctk.CTkButton(
        container_reenter, 
        text="👁️", 
        width=38, 
        height=38, 
        fg_color="#1f3647", 
        hover_color="#2a4b63",
        command=toggle_reenter_key
    )
    btn_show_reenter.pack(side="left")
    def set_new_login():
        nonlocal current_username
        current_key = entry_old_key.get()
        new_user = entry_new_user.get().strip()
        new_key = entry_new_key.get()
        reentered_key = entry_reenter_key.get()
        target_username = current_username if current_username else new_user
        if not target_username:
            messagebox.showerror("Error", "Please enter your current Username.")
            setmkey.lift()
            return
        if not verify_user_login(target_username, current_key):
            messagebox.showerror("Error", "Current Master Key is incorrect.")
            entry_old_key.delete(0, tk.END)
            setmkey.lift()
            return
        if not new_user:
            messagebox.showerror("Error", "New Username cannot be empty.")
            setmkey.lift()
            return
        if not new_key:
            messagebox.showerror("Error", "New Master Key cannot be empty.")
            setmkey.lift()
            return
        if new_key != reentered_key:
            messagebox.showerror("Error", "New Master Keys do not match.")
            entry_new_key.delete(0, tk.END)
            entry_reenter_key.delete(0, tk.END)
            setmkey.lift()
            return
        if sanitize_username(new_user) != sanitize_username(target_username):
            if os.path.exists(get_user_master_path(new_user)):
                messagebox.showerror("Error", f"Username '{new_user}' already exists. Please choose a different name.")
                setmkey.lift()
                return
            old_master = get_user_master_path(target_username)
            old_passwords = get_user_passwords_path(target_username)
            old_fernet = get_user_fernet_path(target_username)
            new_master = get_user_master_path(new_user)
            new_passwords = get_user_passwords_path(new_user)
            new_fernet = get_user_fernet_path(new_user)
            save_user_login(new_user, new_key)
            if os.path.exists(old_passwords):
                try:
                    os.rename(old_passwords, new_passwords)
                except Exception:
                    pass
            if os.path.exists(old_fernet):
                try:
                    os.rename(old_fernet, new_fernet)
                except Exception:
                    pass
            if os.path.exists(old_master):
                try:
                    os.remove(old_master)
                except Exception:
                    pass
        else:
            save_user_login(target_username, new_key)
        messagebox.showinfo("Success", "Login credentials updated successfully.")
        if logged_in_username and app_instance:
            setmkey.destroy()
            messagebox.showinfo("Session Reset", "Credentials updated. Please log in again.")
            app_instance.destroy()
            run_manager_app()
        else:
            setmkey.destroy()
    btn_done = ctk.CTkButton(
        setmkey, 
        text="SAVE NEW CREDENTIALS", 
        command=set_new_login, 
        width=220, 
        height=38, 
        font=ctk.CTkFont(family="Helvetica", size=12, weight="bold"),
        fg_color="#139a8c", 
        hover_color="#18b5a4"
    )
    btn_done.pack(pady=20)
def open_setup_account(prefill_username=None, callback_on_success=None):
    mkey = ctk.CTkToplevel()
    mkey.title("Create Vault Account")
    center_window(mkey, 460, 350)                                     
    mkey.resizable(False, False)
    mkey.grab_set()
    mkey.focus_force()
    lbl_title = ctk.CTkLabel(
        mkey, 
        text="Setup Vault Login Credentials", 
        font=ctk.CTkFont(family="Helvetica", size=18, weight="bold"), 
        text_color="#00ffd2"
    )
    lbl_title.pack(pady=(20, 15))
    entry_user = ctk.CTkEntry(mkey, placeholder_text="Create Username...", width=340, height=38)
    entry_user.pack(pady=6)
    if prefill_username:
        entry_user.insert(0, prefill_username)
    container_1 = ctk.CTkFrame(mkey, fg_color="transparent")
    container_1.pack(pady=6)
    entry_new_key = ctk.CTkEntry(container_1, placeholder_text="Create Master Key...", show="*", width=290, height=38)
    entry_new_key.pack(side="left", padx=(0, 5))
    def toggle_new_key():
        if entry_new_key.cget("show") == "*":
            entry_new_key.configure(show="")
            btn_show_1.configure(text="🙈")
        else:
            entry_new_key.configure(show="*")
            btn_show_1.configure(text="👁️")
    btn_show_1 = ctk.CTkButton(
        container_1, 
        text="👁️", 
        width=38, 
        height=38, 
        fg_color="#1f3647", 
        hover_color="#2a4b63",
        command=toggle_new_key
    )
    btn_show_1.pack(side="left")
    container_2 = ctk.CTkFrame(mkey, fg_color="transparent")
    container_2.pack(pady=6)
    entry_reenter_key = ctk.CTkEntry(container_2, placeholder_text="Re-enter Master Key...", show="*", width=290, height=38)
    entry_reenter_key.pack(side="left", padx=(0, 5))
    def toggle_reenter_key():
        if entry_reenter_key.cget("show") == "*":
            entry_reenter_key.configure(show="")
            btn_show_2.configure(text="🙈")
        else:
            entry_reenter_key.configure(show="*")
            btn_show_2.configure(text="👁️")
    btn_show_2 = ctk.CTkButton(
        container_2, 
        text="👁️", 
        width=38, 
        height=38, 
        fg_color="#1f3647", 
        hover_color="#2a4b63",
        command=toggle_reenter_key
    )
    btn_show_2.pack(side="left")
    def set_initial_login():
        username = entry_user.get().strip()
        new_key = entry_new_key.get()
        reentered_key = entry_reenter_key.get()
        if not username:
            messagebox.showerror("Error", "Username cannot be empty.")
            mkey.lift()
            return
        if os.path.exists(get_user_master_path(username)):
            messagebox.showerror("Error", f"Username '{username}' already exists. Please choose a different name.")
            mkey.lift()
            return
        if not new_key:
            messagebox.showerror("Error", "Master Key cannot be empty.")
            mkey.lift()
            return
        if new_key != reentered_key:
            messagebox.showerror("Error", "Master Keys do not match.")
            entry_new_key.delete(0, tk.END)
            entry_reenter_key.delete(0, tk.END)
            mkey.lift()
            return
        save_user_login(username, new_key)
        messagebox.showinfo("Success", "Vault account created successfully!")
        mkey.destroy()
        if callback_on_success:
            callback_on_success(username)
        else:
            open_login_prompt(username)
    btn_set_key = ctk.CTkButton(
        mkey, 
        text="CREATE VAULT ACCOUNT", 
        command=set_initial_login, 
        width=220, 
        height=38, 
        font=ctk.CTkFont(family="Helvetica", size=12, weight="bold"),
        fg_color="#139a8c", 
        hover_color="#18b5a4"
    )
    btn_set_key.pack(pady=15)
    entry_reenter_key.bind("<Return>", lambda event: set_initial_login())
def open_login_prompt(prefilled_username=None):
    mkey = ctk.CTkToplevel()
    mkey.title("Vault Login Decryption")
    center_window(mkey, 460, 340)
    mkey.resizable(False, False)
    mkey.grab_set()
    mkey.focus_force()
    lbl_title = ctk.CTkLabel(
        mkey, 
        text="Decrypt Credentials Vault", 
        font=ctk.CTkFont(family="Helvetica", size=18, weight="bold"), 
        text_color="#00ffd2"
    )
    lbl_title.pack(pady=(20, 15))
    entry_user = ctk.CTkEntry(mkey, placeholder_text="Username...", width=340, height=38)
    entry_user.pack(pady=6)
    if prefilled_username:
        entry_user.insert(0, prefilled_username)
    else:
        if os.path.exists(get_user_master_path("admin")):
            entry_user.insert(0, "admin")
    entry_container = ctk.CTkFrame(mkey, fg_color="transparent")
    entry_container.pack(pady=6)
    entrymkey = ctk.CTkEntry(entry_container, placeholder_text="Master Key...", show="*", width=290, height=38)
    entrymkey.pack(side="left", padx=(0, 5))
    def toggle_login_pwd():
        if entrymkey.cget("show") == "*":
            entrymkey.configure(show="")
            btn_show.configure(text="🙈")
        else:
            entrymkey.configure(show="*")
            btn_show.configure(text="👁️")
    btn_show = ctk.CTkButton(
        entry_container, 
        text="👁️", 
        width=38, 
        height=38, 
        fg_color="#1f3647", 
        hover_color="#2a4b63",
        command=toggle_login_pwd
    )
    btn_show.pack(side="left")
    def start_progress():
        input_user = entry_user.get().strip()
        input_key = entrymkey.get()
        if verify_user_login(input_user, input_key):
            mkey.destroy()
            btn.pack_forget()
            progress.pack(pady=20)
            manager.update()
            for i in range(1, 101):
                time.sleep(0.01)
                progress.set(i / 100.0)
                manager.update_idletasks()
            manager.destroy()
            openApp(input_user)                                        
        else:
            messagebox.showerror("Error", "Invalid Username or Master Key. Please try again.")
            mkey.lift()
    btn_go = ctk.CTkButton(
        mkey, 
        text="UNLOCK VAULT", 
        command=start_progress, 
        width=200, 
        height=38, 
        font=ctk.CTkFont(family="Helvetica", size=12, weight="bold"),
        fg_color="#139a8c", 
        hover_color="#18b5a4"
    )
    btn_go.pack(pady=10)
    entry_user.bind("<Return>", lambda event: start_progress())
    entrymkey.bind("<Return>", lambda event: start_progress())
    def trigger_create_new():
        mkey.destroy()
        open_setup_account(callback_on_success=open_login_prompt)
    btn_register = ctk.CTkButton(
        mkey, 
        text="Create New Vault Account", 
        fg_color="transparent", 
        hover_color="#182530",
        text_color="#00ffd2", 
        font=ctk.CTkFont(size=11, underline=True, weight="bold"),
        command=trigger_create_new
    )
    btn_register.pack(pady=(5, 10))
def open_masterkey():
    migrate_legacy_files()
    if not any_user_exists():
        open_setup_account(callback_on_success=open_login_prompt)
    else:
        open_login_prompt()
def openApp(username):
    user_passwords_file = get_user_passwords_path(username)
    user_fernet_key_file = get_user_fernet_path(username)
    def load_passwords():
        if not os.path.exists(user_passwords_file):
            with open(user_passwords_file, "w") as file:
                json.dump({}, file)
        with open(user_passwords_file, "r") as file:
            try:
                return json.load(file)
            except json.JSONDecodeError:
                return {}
    def save_passwords(passwords_dict):
        with open(user_passwords_file, "w") as file:
            json.dump(passwords_dict, file, indent=4)
    def encrypt_password(fernet_key, plain_text):
        f = Fernet(fernet_key)
        return f.encrypt(plain_text.encode()).decode()
    def decrypt_password(fernet_key, cipher_text):
        f = Fernet(fernet_key)
        return f.decrypt(cipher_text.encode()).decode()
    passwords = load_passwords()
    key = load_user_fernet_key(username)
    password_visibilities = {}
    def add():
        service = entryService.get().strip().lower()
        username_entry = entryName.get().strip()
        password = entryPassword.get()
        if service and username_entry and password:
            encrypted_password = encrypt_password(key, password)
            if service in passwords:
                for entry in passwords[service]:
                    if entry['username'] == username_entry:
                        entry['password'] = encrypted_password
                        save_passwords(passwords)
                        lbl_vault_status.configure(text=f"✓ Credentials for '{username_entry}' updated!", text_color="#2ecc71")
                        app.after(3000, lambda: lbl_vault_status.configure(text="Vault Active", text_color="#a5b1c2"))
                        clear_entries()
                        update_vault_list(entrySearch.get())
                        return
                passwords[service].append({'username': username_entry, 'password': encrypted_password})
            else:
                passwords[service] = [{'username': username_entry, 'password': encrypted_password}]
            save_passwords(passwords)
            lbl_vault_status.configure(text=f"✓ Added credentials for '{username_entry}'!", text_color="#2ecc71")
            app.after(3000, lambda: lbl_vault_status.configure(text="Vault Active", text_color="#a5b1c2"))
            clear_entries()
            update_vault_list(entrySearch.get())
        else:
            messagebox.showerror("Error", "Please fill in all input fields.")
    def delpwd_service():
        service = entryService.get().strip().lower()
        if not service:
            messagebox.showerror("Error", "Please enter an Account/Service name to delete.")
            return
        if service in passwords:
            if messagebox.askyesno("Confirm Delete", f"Are you sure you want to delete ALL accounts under '{service}'?"):
                del passwords[service]
                save_passwords(passwords)
                lbl_vault_status.configure(text=f"🗑️ Deleted service '{service}'", text_color="#e74c3c")
                app.after(3000, lambda: lbl_vault_status.configure(text="Vault Active", text_color="#a5b1c2"))
                clear_entries()
                update_vault_list(entrySearch.get())
        else:
            messagebox.showwarning("Error", f"Service '{service}' not found.")
    def delpwd_inline(service, username_to_delete):
        if messagebox.askyesno("Confirm Delete", f"Remove '{username_to_delete}' credential from '{service}'?"):
            if service in passwords:
                service_passwords = passwords[service]
                for entry in service_passwords:
                    if entry['username'] == username_to_delete:
                        service_passwords.remove(entry)
                        save_passwords(passwords)
                        if not service_passwords:
                            del passwords[service]
                            save_passwords(passwords)
                        lbl_vault_status.configure(text=f"🗑️ Removed '{username_to_delete}' under '{service}'", text_color="#e74c3c")
                        app.after(3000, lambda: lbl_vault_status.configure(text="Vault Active", text_color="#a5b1c2"))
                        clear_entries()
                        update_vault_list(entrySearch.get())
                        return
    def clear_entries():
        entryService.delete(0, tk.END)
        entryName.delete(0, tk.END)
        entryPassword.delete(0, tk.END)
    def lock_vault():
        if messagebox.askyesno("Lock Vault", "Are you sure you want to lock the vault?"):
            app.destroy()
            run_manager_app()
    def update_vault_list(search_query=""):
        for widget in scrollable_frame.winfo_children():
            widget.destroy()
        search_query = search_query.strip().lower()
        if not passwords:
            lbl_empty = ctk.CTkLabel(
                scrollable_frame, 
                text="No accounts stored in the vault.", 
                font=ctk.CTkFont(size=12, slant="italic"),
                text_color="#a5b1c2"
            )
            lbl_empty.pack(pady=40)
            return
        has_matches = False
        for service in sorted(passwords.keys()):
            service_matches = search_query in service.lower()
            filtered_entries = []
            for entry in passwords[service]:
                if service_matches or search_query in entry['username'].lower():
                    filtered_entries.append(entry)
            if not filtered_entries:
                continue
            has_matches = True
            lbl_sect = ctk.CTkLabel(
                scrollable_frame, 
                text=f"✦ {service.upper()} ✦", 
                font=ctk.CTkFont(family="Helvetica", size=13, weight="bold"),
                text_color="#00ffd2", 
                anchor="w"
            )
            lbl_sect.pack(fill="x", padx=12, pady=(12, 4))
            for idx, entry in enumerate(filtered_entries):
                uname = entry['username']
                encrypted_pwd = entry['password']
                try:
                    decrypted_pwd = decrypt_password(key, encrypted_pwd)
                except Exception:
                    decrypted_pwd = "[Decryption Error]"
                card_frame = ctk.CTkFrame(
                    scrollable_frame, 
                    fg_color="#141f27", 
                    corner_radius=8, 
                    border_width=1, 
                    border_color="#1f3647"
                )
                card_frame.pack(fill="x", padx=10, pady=4)
                card_frame.columnconfigure(0, weight=1)
                card_frame.columnconfigure(1, weight=0)
                card_frame.columnconfigure(2, weight=0)
                card_frame.columnconfigure(3, weight=0)
                text_box = ctk.CTkFrame(card_frame, fg_color="transparent")
                text_box.grid(row=0, column=0, sticky="w", padx=12, pady=8)
                lbl_user = ctk.CTkLabel(
                    text_box, 
                    text=f"User: {uname}", 
                    font=ctk.CTkFont(family="Helvetica", size=12, weight="bold"),
                    text_color="#ffffff", 
                    anchor="w"
                )
                lbl_user.pack(anchor="w")
                vis_key = (service, uname, idx)
                if vis_key not in password_visibilities:
                    password_visibilities[vis_key] = False
                display_pwd = decrypted_pwd if password_visibilities[vis_key] else "••••••••"
                lbl_pass = ctk.CTkLabel(
                    text_box, 
                    text=display_pwd, 
                    font=ctk.CTkFont(family="Consolas", size=12),
                    text_color="#a5b1c2" if not password_visibilities[vis_key] else "#00ffd2", 
                    anchor="w"
                )
                lbl_pass.pack(anchor="w")
                def make_toggle_callback(v_key):
                    return lambda: toggle_inline_password(v_key)
                def make_copy_callback(pwd):
                    return lambda: copy_pwd_to_clipboard(pwd)
                def make_del_callback(srv, usr):
                    return lambda: delpwd_inline(srv, usr)
                btn_eye = ctk.CTkButton(
                    card_frame, 
                    text="👁️" if not password_visibilities[vis_key] else "🙈", 
                    width=32, 
                    height=32, 
                    fg_color="transparent", 
                    hover_color="#243746",
                    font=ctk.CTkFont(size=14),
                    corner_radius=6,
                    command=make_toggle_callback(vis_key)
                )
                btn_eye.grid(row=0, column=1, padx=2, pady=8)
                btn_copy = ctk.CTkButton(
                    card_frame, 
                    text="📋", 
                    width=32, 
                    height=32, 
                    fg_color="transparent", 
                    hover_color="#243746",
                    font=ctk.CTkFont(size=14),
                    corner_radius=6,
                    command=make_copy_callback(decrypted_pwd)
                )
                btn_copy.grid(row=0, column=2, padx=2, pady=8)
                btn_trash = ctk.CTkButton(
                    card_frame, 
                    text="🗑️", 
                    width=32, 
                    height=32, 
                    fg_color="transparent", 
                    hover_color="#5c2626", 
                    text_color="#fc5c65",
                    font=ctk.CTkFont(size=14),
                    corner_radius=6,
                    command=make_del_callback(service, uname)
                )
                btn_trash.grid(row=0, column=3, padx=(2, 10), pady=8)
        if not has_matches:
            lbl_no_match = ctk.CTkLabel(
                scrollable_frame, 
                text="No matching credentials found.", 
                font=ctk.CTkFont(size=12, slant="italic"),
                text_color="#a5b1c2"
            )
            lbl_no_match.pack(pady=40)
    def toggle_inline_password(vis_key):
        password_visibilities[vis_key] = not password_visibilities[vis_key]
        update_vault_list(entrySearch.get())
    def copy_pwd_to_clipboard(pwd):
        app.clipboard_clear()
        app.clipboard_append(pwd)
        app.update()
        lbl_vault_status.configure(text="✓ Copied password to clipboard!", text_color="#2ecc71")
        app.after(2000, lambda: lbl_vault_status.configure(text="Vault Active", text_color="#a5b1c2"))
    app = ctk.CTk()
    app.title("Digital Password Safekeeper")
    width = app.winfo_screenwidth()
    height = app.winfo_screenheight()
    app.geometry(f"{width}x{height}+0+0")
    bg_image = ctk.CTkImage(
        light_image=Image.open(background_image_path),
        dark_image=Image.open(background_image_path),
        size=(width, height)
    )
    background_label = ctk.CTkLabel(app, image=bg_image, text="")
    background_label.place(relwidth=1, relheight=1)
    top_bar = ctk.CTkFrame(app, height=75, fg_color="#0e1821", corner_radius=0, border_width=0)
    top_bar.pack(fill="x", side="top")
    top_bar.pack_propagate(False)
    lbl_logo = ctk.CTkLabel(
        top_bar, 
        text=f"✦ WELCOME, {username.upper()} ✦", 
        font=ctk.CTkFont(family="Helvetica", size=20, weight="bold"), 
        text_color="#ffffff"
    )
    lbl_logo.pack(side="left", padx=30)
    lbl_status_badge = ctk.CTkLabel(
        top_bar, 
        text=" SECURE DECRYPTED SESSION ", 
        font=ctk.CTkFont(family="Helvetica", size=10, weight="bold"),
        text_color="#2ecc71", 
        fg_color="#182c20", 
        corner_radius=4
    )
    lbl_status_badge.pack(side="left", padx=10)
    btn_lock = ctk.CTkButton(
        top_bar, 
        text="🔒 LOCK VAULT", 
        command=lock_vault, 
        width=140, 
        height=38, 
        font=ctk.CTkFont(family="Helvetica", size=12, weight="bold"),
        fg_color="#c0392b", 
        hover_color="#e74c3c"
    )
    btn_lock.pack(side="right", padx=30)
    btn_mkey_header = ctk.CTkButton(
        top_bar, 
        text="🔑 CHANGE VAULT LOGIN", 
        command=lambda: open_setmkey(username, app), 
        width=180, 
        height=38, 
        font=ctk.CTkFont(family="Helvetica", size=12, weight="bold"),
        fg_color="#1f3647", 
        hover_color="#2a4b63"
    )
    btn_mkey_header.pack(side="right", padx=10)
    container = ctk.CTkFrame(app, fg_color="transparent")
    container.pack(fill="both", expand=True, padx=40, pady=30)
    container.columnconfigure(0, weight=11)
    container.columnconfigure(1, weight=10)
    container.rowconfigure(0, weight=1)
    left_frame = ctk.CTkFrame(container, fg_color="#101c26", corner_radius=12, border_width=1, border_color="#1b2e3e")
    left_frame.grid(row=0, column=0, padx=20, pady=10, sticky="nsew")
    left_frame.pack_propagate(False)
    lbl_left_title = ctk.CTkLabel(
        left_frame, 
        text="VAULT CONTROLLER", 
        font=ctk.CTkFont(family="Helvetica", size=18, weight="bold"), 
        text_color="#00ffd2"
    )
    lbl_left_title.pack(pady=(25, 10))
    lbl_service = ctk.CTkLabel(left_frame, text="Account / Service Name", font=ctk.CTkFont(size=12, weight="bold"), text_color="#a5b1c2")
    lbl_service.pack(anchor="w", padx=50, pady=(15, 2))
    entryService = ctk.CTkEntry(left_frame, placeholder_text="e.g. Google, Facebook, Steam...", width=400, height=38)
    entryService.pack(padx=50, pady=(0, 10))
    lbl_name = ctk.CTkLabel(left_frame, text="Username / Email Address", font=ctk.CTkFont(size=12, weight="bold"), text_color="#a5b1c2")
    lbl_name.pack(anchor="w", padx=50, pady=(10, 2))
    entryName = ctk.CTkEntry(left_frame, placeholder_text="e.g. myusername or email@domain.com...", width=400, height=38)
    entryName.pack(padx=50, pady=(0, 10))
    lbl_pwd = ctk.CTkLabel(left_frame, text="Password", font=ctk.CTkFont(size=12, weight="bold"), text_color="#a5b1c2")
    lbl_pwd.pack(anchor="w", padx=50, pady=(10, 2))
    pwd_container = ctk.CTkFrame(left_frame, fg_color="transparent")
    pwd_container.pack(padx=50, pady=(0, 25))
    entryPassword = ctk.CTkEntry(pwd_container, placeholder_text="Password...", show="*", width=350, height=38)
    entryPassword.pack(side="left", padx=(0, 5))
    def pwdshow():
        if entryPassword.cget("show") == "*":
            entryPassword.configure(show="")
            buttonShow.configure(text="🙈")  
        else:
            entryPassword.configure(show="*")
            buttonShow.configure(text="👁️")  
    buttonShow = ctk.CTkButton(
        pwd_container, 
        text="👁️", 
        width=45, 
        height=38, 
        fg_color="#1f3647", 
        hover_color="#2a4b63", 
        command=pwdshow
    )
    buttonShow.pack(side="left")
    btn_add = ctk.CTkButton(
        left_frame, 
        text="SAVE TO VAULT", 
        command=add, 
        width=400, 
        height=42, 
        font=ctk.CTkFont(family="Helvetica", size=14, weight="bold"), 
        fg_color="#139a8c", 
        hover_color="#18b5a4"
    )
    btn_add.pack(pady=10)
    btn_clear = ctk.CTkButton(
        left_frame, 
        text="CLEAR FORM", 
        command=clear_entries, 
        width=400, 
        height=32, 
        font=ctk.CTkFont(size=12), 
        fg_color="#2c3e50", 
        hover_color="#34495e"
    )
    btn_clear.pack(pady=4)
    btn_del = ctk.CTkButton(
        left_frame, 
        text="DELETE ENTIRE SERVICE", 
        command=delpwd_service, 
        width=400, 
        height=32, 
        font=ctk.CTkFont(size=12), 
        fg_color="#c0392b", 
        hover_color="#e74c3c"
    )
    btn_del.pack(pady=4)
    right_frame = ctk.CTkFrame(container, fg_color="#101c26", corner_radius=12, border_width=1, border_color="#1b2e3e")
    right_frame.grid(row=0, column=1, padx=20, pady=10, sticky="nsew")
    right_frame.pack_propagate(False)
    lbl_right_title = ctk.CTkLabel(
        right_frame, 
        text="VAULT DIRECTORY", 
        font=ctk.CTkFont(family="Helvetica", size=18, weight="bold"), 
        text_color="#00ffd2"
    )
    lbl_right_title.pack(pady=(25, 5))
    entrySearch = ctk.CTkEntry(
        right_frame, 
        placeholder_text="🔍 Search service or username...", 
        width=380, 
        height=38, 
        corner_radius=8
    )
    entrySearch.pack(pady=(5, 5))
    entrySearch.bind("<KeyRelease>", lambda event: update_vault_list(entrySearch.get()))
    lbl_vault_status = ctk.CTkLabel(
        right_frame, 
        text="Vault Active", 
        font=ctk.CTkFont(family="Helvetica", size=11, slant="italic"), 
        text_color="#a5b1c2"
    )
    lbl_vault_status.pack(pady=(0, 8))
    scrollable_frame = ctk.CTkScrollableFrame(
        right_frame, 
        width=360, 
        height=400, 
        fg_color="#0c151c", 
        corner_radius=10
    )
    scrollable_frame.pack(fill="both", expand=True, padx=20, pady=(0, 20))
    update_vault_list()
    app.mainloop()
def run_manager_app():
    global manager, progress, btn
    manager = ctk.CTk()
    manager.title("Digital Password Safekeeper")
    width = manager.winfo_screenwidth()
    height = manager.winfo_screenheight()
    manager.geometry(f"{width}x{height}+0+0")
    bg_image = ctk.CTkImage(
        light_image=Image.open(background_image_path_2),
        dark_image=Image.open(background_image_path_2),
        size=(width, height)
    )
    background_label = ctk.CTkLabel(manager, image=bg_image, text="")
    background_label.place(relwidth=1, relheight=1)
    card = ctk.CTkFrame(
        manager, 
        fg_color="#101c26", 
        corner_radius=12, 
        border_width=1, 
        border_color="#1b2e3e"
    )
    card.place(relx=0.25, rely=0.45, anchor="center", relwidth=0.35, relheight=0.42)
    card.pack_propagate(False)
    lbl_welcome = ctk.CTkLabel(
        card, 
        text="DIGITAL PASSWORD\nSAFEKEEPER", 
        font=ctk.CTkFont(family="Helvetica", size=26, weight="bold"), 
        text_color="#ffffff",
        justify="center"
    )
    lbl_welcome.pack(pady=(50, 15))
    lbl_sub = ctk.CTkLabel(
        card, 
        text="Military-Grade Offline Credentials Vault", 
        font=ctk.CTkFont(family="Helvetica", size=13, slant="italic"), 
        text_color="#a5b1c2"
    )
    lbl_sub.pack(pady=(0, 35))
    btn = ctk.CTkButton(
        card, 
        text="START SECURE SESSION", 
        command=open_masterkey, 
        width=250, 
        height=45, 
        font=ctk.CTkFont(family="Helvetica", size=14, weight="bold"), 
        fg_color="#139a8c", 
        hover_color="#18b5a4",
        corner_radius=8
    )
    btn.pack(pady=10)
    progress = ctk.CTkProgressBar(
        card, 
        width=320, 
        height=10, 
        progress_color="#00ffd2", 
        fg_color="#1c2f3e"
    )
    progress.set(0)
    manager.mainloop()
if __name__ == "__main__":
    run_manager_app()
