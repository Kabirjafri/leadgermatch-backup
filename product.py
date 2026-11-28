from workflows import net, state, match
from inputs import parse, whole

TITLE = 'LedgerMatch'
PROMPT = 'Close the campus shop ledger. Find the payout that still needs a follow-up.'

FIELDS = [
    ('events', 'Payment notifications', 'Payment reference, event ID, signed amount (paise)',
     'A,A-01,1000\nA,A-01,1000\nB,B-01,1000'),
    ('settled', 'Settlement lines', 'Line ID, payment reference, settled amount (paise)',
     'S-01,A,500\nS-02,A,500\nS-03,B,900'),
    ('refunds', 'Refund review', 'Payment reference, amount captured, cumulative refund (paise)',
     'A,1000,0\nB,1000,200'),
    ('notes', 'Reviewer follow-up notes (optional)', 'Payment reference, investigation note',
     'B,Follow up with payment gateway on 100 paise shortfall')
]


def normalized(value):
    return value.strip().replace('-', '').upper()


def diagnose_discrepancy(status, expected, settled, settlement_count, has_refund_event):
    gap = abs(expected - settled)
    if status == 'matched':
        return 'Balanced — no action required'
    if status == 'missing':
        return 'Missing transfer — no settlement row received'
    if status == 'excess':
        if settlement_count > 1:
            return f'Excess payout by {gap} paise — verify duplicate settlement lines'
        return f'Excess payout by {gap} paise — gateway over-credited'
    if has_refund_event:
        return f'Short by {gap} paise — verify refund deduction or partial payout'
    return f'Short by {gap} paise — partial payout or gateway fee gap'


def parse_notes(note_rows):
    notes_by_ref = {}
    for idx, row in enumerate(note_rows, 1):
        if not row or all(not cell.strip() for cell in row):
            continue
        if len(row) != 2 or not row[0].strip() or not row[1].strip():
            raise ValueError(f'Reviewer follow-up notes, row {idx}: enter "Payment reference, note".')
        ref_key = normalized(row[0])
        note_text = row[1].strip()
        notes_by_ref[ref_key] = f"{notes_by_ref[ref_key]}; {note_text}" if ref_key in notes_by_ref else note_text
    return notes_by_ref


def evaluate(data):
    events = parse(data['events'], [str, str, int], 'Payment notifications')
    lines = parse(data['settled'], [str, str, int], 'Settlement lines')
    refunds = parse(data['refunds'], [str, whole, int], 'Refund review')
    notes_by_ref = parse_notes(data.get('notes', []))

    if len({i for i, _, _ in lines}) != len(lines):
        raise ValueError('Settlement line IDs must be unique')
    if any(cap == 0 for _, cap, _ in refunds):
        raise ValueError('Refund review: capture must be positive')

    rows = [(ref, amount) for _, ref, amount in lines]
    balances = []

    for ref in dict.fromkeys(normalized(r) for r, _, _ in events):
        ref_events = [(k, a) for r, k, a in events if normalized(r) == ref]
        ref_settlements = [a for r, a in rows if normalized(r) == ref]
        expected = net(ref_events)
        settled = sum(ref_settlements)
        status = match(ref, expected, rows)
        diff = expected - settled
        has_refund_event = any(a < 0 for _, a in ref_events)
        diagnostic = diagnose_discrepancy(
            status, expected, settled, len(ref_settlements), has_refund_event
        )
        reviewer_note = notes_by_ref.get(ref, '—')
        balances.append((ref, expected, settled, diff, status, diagnostic, reviewer_note))

    exceptions = sorted(
        [r for r in balances if r[4] != 'matched'],
        key=lambda r: (-abs(r[3]), r[0])
    )

    total_expected = sum(r[1] for r in balances)
    total_settled = sum(r[2] for r in balances)
    net_variance = total_expected - total_settled
    summary_rows = [[
        len(balances),
        len(exceptions),
        total_expected,
        total_settled,
        net_variance
    ]]

    headers = [
        'Payment',
        'Expected (paise)',
        'Settled (paise)',
        'Difference (paise)',
        'Result',
        'Diagnostic Hint',
        'Reviewer Note'
    ]
    summary_headers = [
        'Total Payments',
        'Open Exceptions',
        'Total Expected (paise)',
        'Total Settled (paise)',
        'Net Outstanding (paise)'
    ]

    return [
        ('Shift Handover Summary', summary_headers, summary_rows),
        ('Follow-up exceptions (Priority Ranked)', headers, exceptions),
        ('All payments', headers, balances),
        ('Refund review', ['Payment', 'Refund state'], [(normalized(r), state(c, v)) for r, c, v in refunds])
    ]
