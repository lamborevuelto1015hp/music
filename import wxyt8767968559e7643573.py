import wx
from datetime import datetime, date
from dateutil.relativedelta import relativedelta
import json
import os

# ---------- CORE LOGIC (REUSABLE) ----------

# >>> MY PART: HOLIDAYS LOGIC (data + loading)
HOLIDAYS_DEFAULT = {
    "2026-01-26": "Republic Day",
    "2026-03-19": "Ugadi",
    "2026-04-20": "Basava Jayanthi",
    "2026-05-01": "May Day",
    "2026-08-15": "Independence Day",
    "2026-10-02": "Gandhi Jayanti"
}

def load_holidays():
    """
    Load holidays from holidays.json if it exists,
    otherwise fall back to the default dictionary above.
    """
    if os.path.exists("holidays.json"):
        with open("holidays.json", "r") as f:
            return json.load(f)
    return HOLIDAYS_DEFAULT

HOLIDAYS = load_holidays()
# <<< MY PART END (HOLIDAYS LOGIC)

def day_of_week(date_str: str) -> str:
    dt = datetime.strptime(date_str, "%Y-%m-%d")
    return dt.strftime("%A")

def calculate_age(dob_str: str):
    dob = date.fromisoformat(dob_str)
    today = date.today()
    delta = relativedelta(today, dob)
    return delta.years, delta.months, delta.days


# ---------- GUI ----------
class MainFrame(wx.Frame):
    def __init__(self):
        super().__init__(None, title="Date & Holiday Tools", size=(560, 500))

        self.target_dt = None
        self.SetBackgroundColour(wx.Colour(30, 30, 46))

        panel = wx.Panel(self)
        panel.SetBackgroundColour(wx.Colour(60, 63, 81))

        notebook = wx.Notebook(panel, style=wx.NB_TOP)
        notebook.SetBackgroundColour(wx.Colour(60, 63, 81))

        font_label = wx.Font(
            10,
            wx.FONTFAMILY_DEFAULT,
            wx.FONTSTYLE_NORMAL,
            wx.FONTWEIGHT_BOLD
        )

        # ---- Day of Week Tab (blue) ----
        tab_day = wx.Panel(notebook)
        tab_day.SetBackgroundColour(wx.Colour(52, 152, 219))

        self.day_entry = wx.TextCtrl(tab_day)
        self.day_label = wx.StaticText(tab_day, label="")
        self.day_label.SetFont(font_label)
        self.day_label.SetForegroundColour(wx.WHITE)

        lbl_day = wx.StaticText(tab_day, label="Date (YYYY-MM-DD):")
        lbl_day.SetFont(font_label)
        lbl_day.SetForegroundColour(wx.WHITE)

        btn_day = wx.Button(tab_day, label="Find Day")
        btn_day.SetBackgroundColour(wx.Colour(41, 128, 185))
        btn_day.SetForegroundColour(wx.WHITE)
        btn_day.Bind(wx.EVT_BUTTON, self.on_find_day)

        s1 = wx.BoxSizer(wx.VERTICAL)
        s1.Add(lbl_day, 0, wx.ALL, 8)
        s1.Add(self.day_entry,0, wx.ALL | wx.EXPAND, 8)
        s1.Add(btn_day, 0, wx.ALL |
        wx.ALIGN_CENTER_HORIZONTAL, 10)       
        s1.Add(self.day_label,100, wx.ALL, 8)
        tab_day.SetSizer(s1)

        notebook.AddPage(tab_day, "Day of Week")

        # ---- Age Calculator Tab (green) ----
        tab_age = wx.Panel(notebook)
        tab_age.SetBackgroundColour(wx.Colour(46, 204, 113))

        self.age_entry = wx.TextCtrl(tab_age)
        self.age_label = wx.StaticText(tab_age, label="")
        self.age_label.SetFont(font_label)
        self.age_label.SetForegroundColour(wx.BLACK)

        lbl_age = wx.StaticText(tab_age, label="DOB (YYYY-MM-DD):")
        lbl_age.SetFont(font_label)
        lbl_age.SetForegroundColour(wx.BLACK)

        btn_age = wx.Button(tab_age, label="Calculate Age")
        btn_age.SetBackgroundColour(wx.Colour(39, 174, 96))
        btn_age.SetForegroundColour(wx.WHITE)
        btn_age.Bind(wx.EVT_BUTTON, self.on_calc_age)

        s2 = wx.BoxSizer(wx.VERTICAL)
        s2.Add(lbl_age, 0, wx.ALL, 8)
        s2.Add(self.age_entry, 0, wx.ALL | wx.EXPAND, 8)
        s2.Add(btn_age, 0, wx.ALL |
        wx.ALIGN_CENTER_HORIZONTAL, 10)             
        s2.Add(self.age_label, 0, wx.ALL, 8)
        tab_age.SetSizer(s2)

        notebook.AddPage(tab_age, "Age Calculator")

        # >>> MY PART: COUNTDOWN GUI (tab + widgets)
        # ---- Countdown Tab (purple) ----
        tab_cd = wx.Panel(notebook)
        tab_cd.SetBackgroundColour(wx.Colour(155, 89, 182))

        # Input where user types target date & time
        self.cd_entry = wx.TextCtrl(tab_cd)

        # Label where remaining time will be shown
        self.cd_label = wx.StaticText(tab_cd, label="")
        self.cd_label.SetFont(font_label)
        self.cd_label.SetForegroundColour(wx.WHITE)

        # Instruction label
        lbl_cd = wx.StaticText(tab_cd, label="Event (YYYY-MM-DD HH:MM):")
        lbl_cd.SetFont(font_label)
        lbl_cd.SetForegroundColour(wx.WHITE)

        # Timer object that will call update_countdown() every minute
        self.timer = wx.Timer(self)
        self.Bind(wx.EVT_TIMER, self.update_countdown, self.timer)

        # Button to start the countdown
        btn_cd = wx.Button(tab_cd, label="Start Countdown")
        btn_cd.SetBackgroundColour(wx.Colour(142, 68, 173))
        btn_cd.SetForegroundColour(wx.WHITE)
        btn_cd.Bind(wx.EVT_BUTTON, self.start_countdown)

        # Layout for countdown tab
        s3 = wx.BoxSizer(wx.VERTICAL)
        s3.Add(lbl_cd, 0, wx.ALL, 8)
        s3.Add(self.cd_entry, 0, wx.ALL | wx.EXPAND, 8)
        s3.Add(btn_cd, 0, wx.ALL |
        wx.ALIGN_CENTER_HORIZONTAL, 10)       
        s3.Add(self.cd_label, 0, wx.ALL, 8)
        tab_cd.SetSizer(s3)

        notebook.AddPage(tab_cd, "Countdown")
        # <<< MY PART END (COUNTDOWN GUI)

        # ---- Holidays Tab (orange) ----
        # (Teammate's GUI part)
        tab_h = wx.Panel(notebook)
        tab_h.SetBackgroundColour(wx.Colour(243, 156, 18))

        self.h_text = wx.TextCtrl(
            tab_h,
            style=wx.TE_MULTILINE | wx.TE_READONLY | wx.BORDER_SUNKEN
        )
        self.h_text.SetBackgroundColour(wx.Colour(250, 250, 250))
        self.h_text.SetForegroundColour(wx.Colour(44, 62, 80))

        btn_refresh = wx.Button(tab_h, label="Refresh")
        btn_refresh.SetBackgroundColour(wx.Colour(211, 84, 0))
        btn_refresh.SetForegroundColour(wx.WHITE)
        btn_refresh.Bind(wx.EVT_BUTTON, self.refresh_holidays)

        s4 = wx.BoxSizer(wx.VERTICAL)
        s4.Add(self.h_text, 1, wx.ALL | wx.EXPAND, 8)
        s4.Add(btn_refresh, 0, wx.ALL | wx.ALIGN_RIGHT, 8)
        tab_h.SetSizer(s4)

        notebook.AddPage(tab_h, "Holidays")

        # ---- Layout ----
        main_sizer = wx.BoxSizer(wx.VERTICAL)
        main_sizer.Add(notebook, 1, wx.EXPAND | wx.ALL, 10)
        panel.SetSizer(main_sizer)

        self.refresh_holidays()
        self.Centre()
        self.Show()

    # ---------- Event Handlers ----------
    def on_find_day(self, event):
        try:
            d = self.day_entry.GetValue()
            self.day_label.SetLabel(f"Day: {day_of_week(d)}")
        except Exception:
            wx.MessageBox("Enter a valid date YYYY-MM-DD", "Error")

    def on_calc_age(self, event):
        try:
            dob = self.age_entry.GetValue()
            years, months, days = calculate_age(dob)
            self.age_label.SetLabel(
                f"Age: {years} years, {months} months, {days} days"
            )
        except Exception:
            wx.MessageBox("Enter a valid DOB YYYY-MM-DD", "Error")

    # >>> MY PART: COUNTDOWN HANDLERS / LOGIC
    def start_countdown(self, event):
        """
        Read the target datetime from the text box,
        parse it, and start the timer if valid.
        """
        try:
            self.target_dt = datetime.strptime(
                self.cd_entry.GetValue(), "%Y-%m-%d %H:%M"
            )
            # Timer ticks every 60000 ms (1 minute)
            self.timer.Start(60000)
            # Immediately show first countdown value
            self.update_countdown(None)
        except Exception:
            wx.MessageBox("Enter datetime as YYYY-MM-DD HH:MM", "Error")

    def update_countdown(self, event):
        """
        Called periodically by wx.Timer.
        Computes remaining time and updates the label.
        """
        if not hasattr(self, "target_dt") or not self.target_dt:
            return

        # Time difference between target and now
        delta = self.target_dt - datetime.now()

        # If event time has passed or is now
        if delta.total_seconds() <= 0:
            self.cd_label.SetLabel("Event started!")
            self.timer.Stop()
            return

        # Convert timedelta into days, hours, minutes
        days = delta.days
        hours, rem = divmod(delta.seconds, 3600)
        minutes, _ = divmod(rem, 60)

        # Show remaining time to the user
        self.cd_label.SetLabel(
            f"{days} days {hours} hours {minutes} minutes"
        )
    # <<< MY PART END (COUNTDOWN HANDLERS)

    # (Teammate's handler: uses HOLIDAYS logic you wrote)
    def refresh_holidays(self, event=None):
        self.h_text.Clear()
        today = date.today()
        self.h_text.AppendText(f"Upcoming holidays from today ({today}):\n\n")
        for d, name in sorted(HOLIDAYS.items()):
            dobj = date.fromisoformat(d)
            if dobj >= today:
                days_left = (dobj - today).days
                self.h_text.AppendText(
                    f"{name}: {d} ({days_left} days) - "
                    f"{dobj.strftime('%A')}\n\n"
                )


# ---------- Run ----------
if __name__ == "__main__":
    app = wx.App(False)
    MainFrame()
    app.MainLoop()
