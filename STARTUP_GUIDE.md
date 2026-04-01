# Claude ↔ TouchDesigner — Startup Guide

## Every time you open TouchDesigner

### Step 1 — Open the right file
Open `CLAUDELINK.toe` (not a blank project).
This file already has the Web Server DAT and callback DAT set up.

### Step 2 — Check the Web Server DAT is active
In TD Textport (Alt+F9), run these one at a time:

```
op('/project1/webserver1').par.callbacks = op('/project1/webserver_callbacks3')
```
```
op('/project1/webserver1').par.active = True
```

### Step 3 — Test the connection
In a Windows terminal (not TD Textport), run:

```
python "D:\FROZONO\DOCUMENTOS\TOUCH DESIGNER - CLAUDE INTEGRATION\test_connection.py"
```

You should see:
```
Status: 200
Response: hello
```

If you see 200 — you're ready. Open Claude Desktop and start building.

---

## If you get 404

The callback DAT got overwritten or the server went inactive. Fix it:

**1. Reload the callback script:**
```
p = r'D:\FROZONO\DOCUMENTOS\TOUCH DESIGNER - CLAUDE INTEGRATION\td_callback_final.py'
```
```
op('/project1/webserver_callbacks3').text = open(p).read()
```

**2. Relink and reactivate:**
```
op('/project1/webserver1').par.callbacks = op('/project1/webserver_callbacks3')
```
```
op('/project1/webserver1').par.active = True
```

**3. Test again.**

---

## If you open a brand new .toe file (not CLAUDELINK.toe)

You need to recreate the Web Server DAT from scratch. Run in Textport one line at a time:

```
dat = op('/project1').create(textDAT, 'webserver_callbacks')
```
```
p = r'D:\FROZONO\DOCUMENTOS\TOUCH DESIGNER - CLAUDE INTEGRATION\td_callback_final.py'
```
```
dat.text = open(p).read()
```
```
ws = op('/project1').create(webserverDAT, 'webserver1')
```
```
ws.par.port = 9980
```
```
ws.par.callbacks = dat
```
```
ws.par.active = True
```

Then test the connection and save:
```
project.save()
```

---

## Quick reference

| Thing | Value |
|---|---|
| Web Server DAT | `/project1/webserver1` |
| Callbacks DAT | `/project1/webserver_callbacks3` |
| Port | `9980` |
| Callback file | `td_callback_final.py` |
| Test script | `test_connection.py` |
| Project file | `CLAUDELINK.toe` |
| Textport shortcut | `Alt+F9` |
