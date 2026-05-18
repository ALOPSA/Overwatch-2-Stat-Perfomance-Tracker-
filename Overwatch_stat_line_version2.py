'''
6/24/2025, updated values, but there was a rank reset. So scrapping current data and backing up data
added player profiles
compare players  
view stats 
MVP and custom weights
'''
# fix GUI and 6v6 5v5
import tkinter as tk
from tkinter import ttk, messagebox
import json
import os
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg



# Players list including Vegeta
all_players = ["danylan572", "mrqdog", "n3rf_gains", "macicar", "lourutu", "sunmoon471", "vegeta","Jojouigi"]

# Default weights (can be customized)
role_weights = {
    "dps": {
        "elim": 2.0,
        "assists": 1.5,
        "deaths": -1.5,
        "damage": 1/75,
        "healing": 0,
        "mitigated": 0
    },
    "support": {
        "elim": 1.5,
        "assists": 1.7,
        "deaths": -1.2,
        "damage": 1/150,
        "healing": 1/70,
        "mitigated": 0
    },
    "tank": {
        "elim": 1.3,
        "assists": 1.4,
        "deaths": -2.0,
        "damage": 1/110,
        "healing": 1/250,
        "mitigated": 1/100
    }
}

# Data file for saving matches
DATA_FILE = "overwatch_matches.json"

# Load matches or create empty
if os.path.exists(DATA_FILE):
    with open(DATA_FILE, "r") as f:
        matches = json.load(f)
else:
    matches = []

# Save matches to file
def save_matches():
    with open(DATA_FILE, "w") as f:
        json.dump(matches, f, indent=2)



# Calculate performance score for a player given stats and role weights
def calc_performance(stats, role, mode="5v5"):
    if mode == "6v6":
        # Use averaged weights across all roles for 6v6 mode
        weights = {"elim": 0, "assists": 0, "deaths": 0, "damage": 0, "healing": 0, "mitigated": 0}
        for r_weights in role_weights.values():
            for key in weights:
                weights[key] += r_weights[key]
        for key in weights:
            weights[key] /= len(role_weights)
        w = weights
    else:
        w = role_weights[role]

    score = (
        stats['eliminations'] * w['elim'] +
        stats['assists'] * w['assists'] +
        stats['damage'] * w['damage'] +
        stats['healing'] * w['healing'] +
        stats['mitigated'] * w['mitigated'] +
        stats['deaths'] * w['deaths']
    )
    return score

# Aggregate stats per player across matches
def aggregate_player_stats(mode="5v5"):
    player_data = {p: {"eliminations":0,"assists":0,"deaths":0,"damage":0,"healing":0,"mitigated":0,"matches":0,"wins":0,"roles":{}} for p in all_players}
    for match in matches:
        if match.get("mode", "5v5") != mode:
            continue  # skip matches that don't match the selected mode
        for player, stats in match["players"].items():
            if player not in all_players:
                continue
            role = stats.get("role", "dps")
            if role not in player_data[player]["roles"]:
                player_data[player]["roles"][role] = {"eliminations":0,"assists":0,"deaths":0,"damage":0,"healing":0,"mitigated":0,"matches":0}
            p_role = player_data[player]["roles"][role]
            # Sum role-specific stats
            for key in p_role:
                if key != "matches":
                    p_role[key] += stats.get(key, 0)
            p_role["matches"] += 1
            
            # Sum overall stats
            for key in player_data[player]:
                if key not in ["matches", "wins", "roles"]:
                    player_data[player][key] += stats.get(key, 0)
            player_data[player]["matches"] += 1
            if match.get("win", False):
                player_data[player]["wins"] += 1
    return player_data

# -------------------
# GUI code starts here
# -------------------

root = tk.Tk()
root.iconbitmap("celtics_shaq.ico")

root.title("Fraud watch")
style = ttk.Style()
style.theme_use('clam')

# Responsive layout
root.columnconfigure(0, weight=1)
root.rowconfigure(0, weight=1)

mainframe = ttk.Frame(root, padding=10)
mainframe.grid(sticky="NSEW")
mainframe.columnconfigure(0, weight=2)

# Input fields container
input_container = ttk.Frame(mainframe)
input_container.grid(row=0, column=0, sticky="NSEW")

input_container.columnconfigure(0, weight=1)
input_container.rowconfigure(0, weight=1)

# Scrollable frame for player stats entry
canvas = tk.Canvas(input_container, height=400)
scrollbar = ttk.Scrollbar(input_container, orient="vertical", command=canvas.yview)
scroll_frame = ttk.Frame(canvas)

scroll_frame.bind(
    "<Configure>",
    lambda e: canvas.configure(
        scrollregion=canvas.bbox("all")
    )
)

canvas.create_window((0,0), window=scroll_frame, anchor="nw")
canvas.configure(yscrollcommand=scrollbar.set)

canvas.grid(row=0, column=0, sticky="NSEW")
scrollbar.grid(row=0, column=1, sticky="NSEW")

# Make scroll_frame columns expandable
scroll_frame.columnconfigure(0, weight=1)
scroll_frame.columnconfigure(1, weight=1)
scroll_frame.columnconfigure(2, weight=1)

# Dynamic entry widgets dictionary
entry_widgets = {}

roles = ["dps", "support", "tank"]

# Create input rows for each player with frame + label (to fix cropping)
for idx, player in enumerate(all_players):
    # Use Frame instead of LabelFrame to avoid title cropping
    frame = ttk.Frame(scroll_frame, relief="groove", borderwidth=2)
    frame.config(width=220)
    frame.grid(row=idx // 3, column=idx % 3, padx=5, pady=5, sticky="NSEW")
    
    # Player name label at top
    name_label = ttk.Label(frame, text=player, font=("Arial", 10, "bold"))
    name_label.grid(row=0, column=0, columnspan=2, sticky="W", padx=5, pady=(5,10))
    
    # Make frame columns resizable
    frame.columnconfigure(1, weight=1)
    frame.columnconfigure(1, weight=2)
    
    # Role selector (combobox)
    ttk.Label(frame, text="Role").grid(row=1, column=0, sticky="W", padx=(5,2), pady=2)
    role_var = tk.StringVar(value="dps")
    role_cb = ttk.Combobox(frame, textvariable=role_var, values=roles, state="readonly", width=8)
    role_cb.grid(row=1, column=1, sticky="EW", padx=(2,5), pady=2)
    
    # Stat entries start from row 2
    stats = ["eliminations", "assists", "deaths", "damage", "healing", "mitigated"]
    stat_vars = {}
    for i, stat in enumerate(stats):
        ttk.Label(frame, text=stat.capitalize()).grid(row=2 + i, column=0, sticky="W", padx=(5,2), pady=2)
        sv = tk.StringVar(value="0")
        ent = ttk.Entry(frame, width=12, textvariable=sv)
        ent.grid(row=2 + i, column=1, sticky="EW", padx=(2,5), pady=2)
        stat_vars[stat] = sv

        present_var = tk.BooleanVar(value=True)
        present_chk = ttk.Checkbutton(frame, text="Present", variable=present_var)
        present_chk.grid(row=8, column=0, columnspan=2, pady=(4, 2))

        entry_widgets[player] = {
                "role": role_var,
                "stats": stat_vars,
                "present": present_var
        }
# Win/Loss selector
win_var = tk.StringVar(value="Win")
ttk.Label(mainframe, text="Match Result:").grid(row=1, column=0, sticky="W", pady=(10,0))
win_cb = ttk.Combobox(mainframe, values=["Win", "Loss"], textvariable=win_var, state="readonly", width=6)
win_cb.grid(row=1, column=0, sticky="E", pady=(10,0))
match_type_var = tk.StringVar(value="5v5")
ttk.Label(mainframe, text="Match Type:").grid(row=1, column=1, sticky="W", pady=(10,0))
match_type_cb = ttk.Combobox(mainframe, values=["5v5", "6v6"], textvariable=match_type_var, state="readonly", width=6)
match_type_cb.grid(row=1, column=1, sticky="E", pady=(10,0))


# 5v5 or 6v6

mode_var = tk.StringVar(value="5v5")
ttk.Label(mainframe, text="Match Mode:").grid(row=1, column=1, sticky="W", pady=(10, 0), padx=(10, 0))
mode_cb = ttk.Combobox(mainframe, values=["5v5", "6v6"], textvariable=mode_var, state="readonly", width=6)
mode_cb.grid(row=1, column=1, sticky="E", pady=(10, 0))


# Submit match button
def submit_match():
    match_entry = {"players": {}, "win": (win_var.get() == "Win"), "mode": mode_var.get()}
    for player in all_players:
        if not entry_widgets[player]["present"].get():
            continue  # Skip player if not present

        try:
            stats = {stat: int(entry_widgets[player]["stats"][stat].get()) for stat in entry_widgets[player]["stats"]}
            role = entry_widgets[player]["role"].get()
        except ValueError:
            messagebox.showerror("Invalid Input", f"Please enter valid integers for {player}.")
            return

        # Add player stats and role inside the loop:
        match_entry["players"][player] = stats
        match_entry["players"][player]["role"] = role

    matches.append(match_entry)
    save_matches()
    messagebox.showinfo("Success", "Match data saved.")
    
    # Clear inputs
    for player in all_players:
        for stat in entry_widgets[player]["stats"]:
            entry_widgets[player]["stats"][stat].set("0")
        entry_widgets[player]["role"].set("dps")
        entry_widgets[player]["present"].set(True)  # Reset presence checkbox


submit_btn = ttk.Button(mainframe, text="Submit Match", command=submit_match)
submit_btn.grid(row=2, column=0, sticky="EW", pady=10)

# ---- View Stats Leaderboard ----
def open_stats_window():
    mode = match_type_var.get()  # or mode_var.get(), whichever you use
    player_data = aggregate_player_stats(mode=mode)
    win = tk.Toplevel(root)
    win.title("View Stats Leaderboard")

    columns = ["Player", "Role", "Performance", "K/D Ratio", "Win Rate", "Matches"]

    tree = ttk.Treeview(win, columns=columns, show="headings")
    for col in columns:
        tree.heading(col, text=col)
        tree.column(col, width=100, anchor="center")

    for player, data in player_data.items():
        total_matches = data["matches"]
        wins = data["wins"]
        if total_matches == 0:
            continue
        for role, rdata in data["roles"].items():
            if rdata["matches"] == 0:
                continue
            avg_stats = {k: v / rdata["matches"] for k, v in rdata.items() if k != "matches"}
            perf = calc_performance(avg_stats, role, match_type_var.get())
            kdr = avg_stats["eliminations"] / avg_stats["deaths"] if avg_stats["deaths"] > 0 else avg_stats["eliminations"]
            win_rate = (wins / total_matches) * 100
            tree.insert("", "end", values=[player, role.capitalize(), f"{perf:.2f}", f"{kdr:.2f}", f"{win_rate:.1f}%", rdata["matches"]])

    tree.pack(fill="both", expand=True)

stats_btn = ttk.Button(mainframe, text="View Stats", command=open_stats_window)
stats_btn.grid(row=6, column=0, sticky="EW", pady=5)

#---- open view stat
def open_view_stats_by_role():
    mode = match_type_var.get()
    player_data = aggregate_player_stats(mode=mode)
    win = tk.Toplevel(root)
    win.title("View Stats by Role")
    win.geometry("900x700")

    notebook = ttk.Notebook(win)
    notebook.pack(fill="both", expand=True)

    def create_role_tab(role_name):
        frame = ttk.Frame(notebook)
        notebook.add(frame, text=role_name.capitalize())

        cols = ("Player", "Perf Score", "K/D", "Win Rate", "Matches")
        tree = ttk.Treeview(frame, columns=cols, show="headings", height=20)
        for col in cols:
            tree.heading(col, text=col)
            tree.column(col, width=130, anchor="center")
        tree.pack(fill="both", expand=True)

        for player in all_players:
            pdata = player_data.get(player, {})
            rdata = pdata.get("roles", {}).get(role_name, {})
            if not rdata or rdata.get("matches", 0) == 0:
                continue

            matches = rdata["matches"]
            elims = rdata.get("eliminations", 0)
            deaths = rdata.get("deaths", 1)  # Avoid division by zero
            wins = pdata.get("wins", 0)

            kd = elims / deaths if deaths > 0 else elims
            wr = (wins / pdata["matches"]) * 100 if pdata["matches"] > 0 else 0

            avg_stats = {k: rdata[k] / matches for k in rdata if k != "matches"}
            perf_score = calc_performance(avg_stats, role_name)

            tree.insert("", "end", values=(player, f"{perf_score:.2f}", f"{kd:.2f}", f"{wr:.1f}%", matches))

    for role in ["dps", "support", "tank"]:
        create_role_tab(role)

view_stats_btn = ttk.Button(mainframe, text="View Stats", command=open_view_stats_by_role)
view_stats_btn.grid(row=6, column=0, sticky="EW", pady=5)

#---New season---
def start_new_season():
    import datetime
    if not matches:
        messagebox.showinfo("No Data", "No matches to archive.")
        return

    timestamp = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
    backup_file = f"backup_season_{timestamp}.json"
    with open(backup_file, "w") as f:
        json.dump(matches, f, indent=2)

    matches.clear()
    save_matches()
    messagebox.showinfo("New Season", f"Season reset!\nBackup saved as {backup_file}")


reset_btn = ttk.Button(mainframe, text="Start New Season", command=start_new_season)
reset_btn.grid(row=7, column=0, sticky="EW", pady=5)

# ---- Custom Weights Window ----
def open_weights_window():
    win = tk.Toplevel(root)
    win.title("Custom Scoring Weights")

    weight_vars = {}
    row = 0
    for role in role_weights:
        ttk.Label(win, text=role.capitalize(), font=("Arial", 10, "bold")).grid(row=row, column=0, columnspan=2, sticky="W", pady=5)
        row += 1
        for stat, default_w in role_weights[role].items():
            ttk.Label(win, text=stat.capitalize()).grid(row=row, column=0, sticky="E")
            var = tk.DoubleVar(value=default_w)
            ent = ttk.Entry(win, textvariable=var, width=12)
            ent.grid(row=row, column=1, sticky="W")
            weight_vars[(role, stat)] = var
            row += 1

    def save_weights():
        for (role, stat), var in weight_vars.items():
            role_weights[role][stat] = var.get()
        messagebox.showinfo("Saved", "Weights updated.")
        win.destroy()

    ttk.Button(win, text="Save", command=save_weights).grid(row=row, column=0, columnspan=2, pady=10)

weights_btn = ttk.Button(mainframe, text="Custom Weights", command=open_weights_window)
weights_btn.grid(row=3, column=0, sticky="EW", pady=5)

# ---- Player Profiles Window ----
def open_profiles_window():
    mode = match_type_var.get()
    player_data = aggregate_player_stats(mode=mode)
    win = tk.Toplevel(root)
    win.title("Player Profiles")
    win.geometry("800x600")

    # Listbox to select player
    lb = tk.Listbox(win)
    lb.grid(row=0, column=0, sticky="NS", padx=5, pady=5)
    for p in all_players:
        lb.insert(tk.END, p)

    # Text area for stats display
    txt = tk.Text(win, width=60)
    txt.grid(row=0, column=1, sticky="NSEW", padx=5, pady=5)

    # Matplotlib figure for performance graph
    fig, ax = plt.subplots(figsize=(5,4))
    canvas = FigureCanvasTkAgg(fig, master=win)
    canvas.get_tk_widget().grid(row=1, column=0, columnspan=2, sticky="NSEW")

    win.grid_rowconfigure(0, weight=1)
    win.grid_columnconfigure(1, weight=1)

    def show_profile(event=None):
        selection = lb.curselection()
        if not selection:
            return
        player = lb.get(selection[0])
        data = player_data.get(player)
        if not data or data["matches"] == 0:
            txt.delete("1.0", tk.END)
            txt.insert(tk.END, f"No data for {player}")
            ax.clear()
            canvas.draw()
            return

        txt.delete("1.0", tk.END)
        txt.insert(tk.END, f"Player: {player}\n")
        txt.insert(tk.END, f"Matches Played: {data['matches']}\n")
        txt.insert(tk.END, f"Wins: {data['wins']} ({(data['wins']/data['matches']*100):.1f}%)\n")
        txt.insert(tk.END, f"Total Eliminations: {data['eliminations']}\n")
        txt.insert(tk.END, f"Total Assists: {data['assists']}\n")
        txt.insert(tk.END, f"Total Deaths: {data['deaths']}\n")
        txt.insert(tk.END, f"Total Damage: {data['damage']}\n")
        txt.insert(tk.END, f"Total Healing: {data['healing']}\n")
        txt.insert(tk.END, f"Total Mitigated: {data['mitigated']}\n\n")

        # Show per role averages and performance score
        txt.insert(tk.END, "Role breakdown:\n")
        for role, rdata in data["roles"].items():
            if rdata["matches"] == 0:
                continue
            avg_stats = {k: v / rdata["matches"] for k,v in rdata.items() if k != "matches"}
            perf = calc_performance(avg_stats, role, mode="5v5")
            txt.insert(tk.END, f"  {role.capitalize()} - Matches: {rdata['matches']}, Perf: {perf:.2f}\n")

        # Plot performance score over matches (if possible)
        perf_scores = []
        for match in matches:
            pstats = match["players"].get(player)
            if pstats:
                mode = match.get("mode", "5v5")
                perf_scores.append(calc_performance(pstats, role, match.get("type", "5v5")))


        ax.clear()
        if perf_scores:
            ax.plot(perf_scores, marker="o")
            ax.set_title(f"Performance Over Last {len(perf_scores)} Matches")
            ax.set_xlabel("Match Number")
            ax.set_ylabel("Performance Score")
        else:
            ax.text(0.5,0.5,"No data to plot", ha='center', va='center')
        canvas.draw()

    lb.bind("<<ListboxSelect>>", show_profile)
    lb.selection_set(0)
    show_profile()

profile_btn = ttk.Button(mainframe, text="Player Profiles", command=open_profiles_window)
profile_btn.grid(row=4, column=0, sticky="EW", pady=5)

# ---- Player Comparison Window ----
def open_comparison_window():
    mode = match_type_var.get()
    player_data = aggregate_player_stats(mode=mode)
    win = tk.Toplevel(root)
    win.title("Player Comparison")
    win.geometry("600x400")

    ttk.Label(win, text="Select Player 1").grid(row=0, column=0, padx=5, pady=5)
    ttk.Label(win, text="Select Player 2").grid(row=0, column=1, padx=5, pady=5)

    p1_var = tk.StringVar(value=all_players[0])
    p2_var = tk.StringVar(value=all_players[1])

    p1_cb = ttk.Combobox(win, values=all_players, textvariable=p1_var, state="readonly")
    p2_cb = ttk.Combobox(win, values=all_players, textvariable=p2_var, state="readonly")
    p1_cb.grid(row=1, column=0, padx=5, pady=5)
    p2_cb.grid(row=1, column=1, padx=5, pady=5)

    txt = tk.Text(win, width=60, height=15)
    txt.grid(row=2, column=0, columnspan=2, padx=5, pady=5)

    def compare_players():
        player1 = p1_var.get()
        player2 = p2_var.get()
        if player1 == player2:
            messagebox.showwarning("Warning", "Select two different players.")
            return
        data1 = player_data.get(player1)
        data2 = player_data.get(player2)
        if not data1 or not data2:
            messagebox.showerror("Error", "Player data missing.")
            return

        txt.delete("1.0", tk.END)
        txt.insert(tk.END, f"Comparison between {player1} and {player2}:\n\n")

        # Basic comparison: matches, wins, average perf
        def avg_perf(data):
            total_perf = 0
            total_matches = 0
            for role, rdata in data["roles"].items():
                if rdata["matches"] > 0:
                    avg_stats = {k: v / rdata["matches"] for k,v in rdata.items() if k != "matches"}
                total_perf += calc_performance(avg_stats, role, mode="5v5") * rdata["matches"]
                total_matches += rdata["matches"]
            return total_perf / total_matches if total_matches > 0 else 0

        txt.insert(tk.END, f"{player1} - Matches: {data1['matches']}, Wins: {data1['wins']}, Avg Perf: {avg_perf(data1):.2f}\n")
        txt.insert(tk.END, f"{player2} - Matches: {data2['matches']}, Wins: {data2['wins']}, Avg Perf: {avg_perf(data2):.2f}\n")

    compare_btn = ttk.Button(win, text="Compare", command=compare_players)
    compare_btn.grid(row=3, column=0, columnspan=2, pady=10)

comparison_btn = ttk.Button(mainframe, text="Compare Players", command=open_comparison_window)
comparison_btn.grid(row=5, column=0, sticky="EW", pady=5)
#------ MVP per role
def open_role_mvp_window():
    mode = match_type_var.get()
    player_data = aggregate_player_stats(mode=mode)
    win = tk.Toplevel(root)
    win.title("Top Performers by Role")
    win.geometry("400x500")

    header = tk.Label(win, text="🏆 Role MVPs", font=("Arial", 14, "bold"))
    header.pack(pady=10)

    display = tk.Text(win, width=40, height=30)
    display.pack(padx=10, pady=10)

    role_top_scores = {role: [] for role in roles}

    for player, pdata in player_data.items():
        for role, rstats in pdata["roles"].items():
            if rstats["matches"] == 0:
                continue
            avg_stats = {k: v / rstats["matches"] for k, v in rstats.items() if k != "matches"}
            perf = calc_performance(avg_stats, role, match_type_var.get())
            role_top_scores[role].append((player, perf))

    for role in roles:
        display.insert(tk.END, f"{role.capitalize()} MVPs:\n")
        top3 = sorted(role_top_scores[role], key=lambda x: x[1], reverse=True)[:3]
        for i, (player, score) in enumerate(top3, start=1):
            display.insert(tk.END, f"  {i}. {player} — {score:.2f}\n")
        display.insert(tk.END, "\n")
mvp_btn = ttk.Button(mainframe, text="Role MVPs", command=open_role_mvp_window)
mvp_btn.grid(row=8, column=0, sticky="EW", pady=5)
# ---- View Stats Leaderboard ----
def open_stats_window():
    mode = match_type_var.get()
    player_data = aggregate_player_stats(mode=mode)
    win = tk.Toplevel(root)
    win.title("View Stats Leaderboard")

    columns = ["Player", "Role", "Performance", "K/D Ratio", "Win Rate", "Matches"]

    tree = ttk.Treeview(win, columns=columns, show="headings")
    for col in columns:
        tree.heading(col, text=col)
        tree.column(col, width=100, anchor="center")

    for player, data in player_data.items():
        total_matches = data["matches"]
        wins = data["wins"]
        if total_matches == 0:
            continue
        for role, rdata in data["roles"].items():
            if rdata["matches"] == 0:
                continue
            avg_stats = {k: v / rdata["matches"] for k, v in rdata.items() if k != "matches"}
            perf = calc_performance(avg_stats, role, match_type_var.get())
            kdr = avg_stats["eliminations"] / avg_stats["deaths"] if avg_stats["deaths"] > 0 else avg_stats["eliminations"]
            win_rate = (wins / total_matches) * 100
            tree.insert("", "end", values=[player, role.capitalize(), f"{perf:.2f}", f"{kdr:.2f}", f"{win_rate:.1f}%", rdata["matches"]])

    tree.pack(fill="both", expand=True)


root.mainloop()
