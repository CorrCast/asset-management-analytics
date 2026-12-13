"""Three synthetic asset management cases. Run with Python 3.9+."""
from math import ceil


def shortlist(crm, marketing, mandates):
    """Join by firm ID. Missing mandate data requires manual review."""
    ranked = []
    for firm, (stage, permitted) in crm.items():
        if not permitted or firm not in mandates:
            continue
        fit, ticket = mandates[firm]
        if not fit:
            continue
        events = marketing.get(firm, set())
        score = {"Inquiry": 10, "Meeting": 30, "Diligence": 50}[stage]
        score += 20 * ("webinar" in events) + 30 * ("request" in events)
        ranked.append((score, ticket, firm))
    return sorted(ranked, reverse=True)


def channel_cost(spend, leads, meetings, qualified):
    """One source per firm, same observation window for each cohort."""
    if not (0 <= qualified <= meetings <= leads) or spend < 0:
        raise ValueError("Invalid funnel")
    return spend / qualified if qualified else float("inf")


def required_assets(aum, current_bp, proposed_bp, variable_bp):
    """Assets needed to preserve annual contribution at a new fee."""
    if proposed_bp <= variable_bp:
        raise ValueError("Proposed fee must cover variable costs")
    return ceil(aum * (current_bp - variable_bp) / (proposed_bp - variable_bp))


if __name__ == "__main__":
    # CRM stage and outreach permission
    crm = {"A": ("Meeting", True), "B": ("Diligence", True),
           "C": ("Diligence", False), "D": ("Inquiry", True),
           "E": ("Meeting", True)}
    # Unique signals during the last 30 days
    signals = {"A": {"webinar", "request"}, "C": {"request", "webinar"},
               "D": {"request"}}
    # External strategy compatibility and indicative ticket in millions
    mandates = {"A": (True, 5), "B": (True, 12), "C": (True, 20),
                "D": (False, 8)}
    picks = shortlist(crm, signals, mandates)
    assert picks == [(80, 5, "A"), (50, 12, "B")]
    print("Priority | Ticket ($M) | Firm")
    for score, ticket, firm in picks:
        print(f"{score:8} | {ticket:11} | {firm}")

    channels = {"Webinar": (6000, 180, 18, 4),
                "Roundtable": (9000, 45, 15, 9)}
    for name, funnel in channels.items():
        print(f"{name} per qualified opportunity: ${channel_cost(*funnel):,.0f}")
    assert channel_cost(500, 5, 0, 0) == float("inf")
    assert channel_cost(*channels["Roundtable"]) == 1000

    for fee in (75, 70, 65, 60):
        assets = required_assets(50_000_000, 75, fee, 15)
        print(f"{fee} bp requires ${assets:,}")
    assert required_assets(50_000_000, 75, 65, 15) == 60_000_000
