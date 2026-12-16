"""Synthetic workflow rules for Streaming Catalog Release."""
SPEC = {
  "title": "Streaming Catalog Release",
  "summary": "Rehearse editorial review of synthetic title release windows without hosting media, copyrighted content, or streaming services.",
  "fields": [
    [
      "title",
      "Synthetic title",
      "text"
    ],
    [
      "embargo",
      "Earliest release date",
      "date"
    ],
    [
      "markets",
      "Permitted market label",
      "select",
      [
        "demo-in",
        "demo-eu",
        "demo-global"
      ]
    ],
    [
      "editor",
      "Editor alias",
      "text"
    ]
  ],
  "action": "Review or release title",
  "change": [
    [
      "mode",
      "Action",
      "select",
      [
        "approve",
        "release",
        "withdraw"
      ]
    ],
    [
      "actor",
      "Staff alias",
      "text"
    ],
    [
      "market",
      "Market",
      "select",
      [
        "demo-in",
        "demo-eu",
        "demo-global"
      ]
    ],
    [
      "date",
      "Effective date",
      "date"
    ]
  ]
}
DEMO = {"title":"Demo documentary","embargo":"2030-01-20","markets":"demo-in","editor":"demo-editor"}
STEP = {"mode":"approve","actor":"demo-reviewer","market":"demo-in","date":"2030-01-20"}
FAIL = {"mode":"release","actor":"demo-editor","market":"demo-in","date":"2030-01-20"}

def initialize(data, records):
    return {**data, "status": "draft", "reviewer": None, "release_date": None}

def transition(data, record, records):
    if data["market"] != record["markets"]:
        raise Policy("Market is outside the recorded rights window")
    mode, state = data["mode"], record["status"]
    if mode == "approve":
        if state != "draft" or data["actor"].casefold() == record["editor"].casefold():
            raise Policy("A different reviewer must approve a draft")
        return {**record, "status": "approved", "reviewer": data["actor"]}
    if mode == "release":
        if state != "approved" or data["date"] < record["embargo"]:
            raise Policy("Release requires approval and an effective date on or after embargo")
        return {**record, "status": "released", "release_date": data["date"]}
    if state != "released" or data["date"] < record["release_date"]:
        raise Policy("Withdrawals require a released title and an effective date on or after release")
    return {**record, "status": "withdrawn"}

def decorate(record):
    return record
