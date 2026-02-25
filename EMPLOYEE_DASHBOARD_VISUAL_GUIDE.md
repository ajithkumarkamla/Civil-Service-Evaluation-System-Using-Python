# Employee Dashboard - Visual Layout Guide

## Dashboard Layout

```
┌─────────────────────────────────────────────────────────────────────┐
│  My Dashboard                    [Apply Leave] [View Profile]       │
├─────────────────────────────────────────────────────────────────────┤
│                                                                      │
│  ┌──────────┐  ┌──────────┐  ┌──────────┐  ┌──────────┐          │
│  │📅 71.7%  │  │⭐ 8.5/10 │  │⏳ 2      │  │🏆 66.67  │          │
│  │Attendance│  │Avg Perf  │  │Pending   │  │Overall   │          │
│  │This Month│  │Rating    │  │Leaves    │  │Score     │          │
│  └──────────┘  └──────────┘  └──────────┘  └──────────┘          │
│                                                                      │
├──────────────────────────────────┬───────────────────────────────────┤
│                                  │                                   │
│  👤 Personal Information         │  📊 Evaluation Score Breakdown    │
│  ┌────────┐                      │                                   │
│  │ Photo  │  Employee ID: CS001  │      66.67 / 100                 │
│  │        │  Name: John Doe      │                                   │
│  └────────┘  Dept: IT            │  Attendance:  ████████░░ 71.67%  │
│              Designation: Officer │  Performance: ████████░░ 77.67%  │
│              Joining: 2023-01-15  │  Complaints:  ██░░░░░░░░ 0.00   │
│                                  │                                   │
├──────────────────────────────────┼───────────────────────────────────┤
│                                  │                                   │
│  📅 Attendance (Last 30 Days)    │  ⬆️ Promotion Eligibility         │
│                                  │                                   │
│     31 Days      70.97%          │  ⚠️ Not Eligible Yet             │
│   Total Days   Attendance        │                                   │
│                                  │  Minimum 3 years of service      │
│  ✅ 22 Present  ❌ 5 Absent      │  required                         │
│  📅 4 Leave     ⏰ 0 Half Day    │                                   │
│                                  │  Promotion Criteria:              │
│  [View All Attendance]           │  ✓ Service Years: Min 3 years    │
│                                  │  ✓ Performance: Above 7/10        │
│                                  │  ✓ Attendance: Above 80%          │
│                                  │  ✓ Complaints: Less than 3        │
│                                  │                                   │
├──────────────────────────────────┼───────────────────────────────────┤
│                                  │                                   │
│  🕐 Recent Activities            │  📅 My Leave Applications         │
│                                  │                        [+ Apply]  │
│  ✅ Marked Present on 2026-02-17 │                                   │
│     Feb 17, 2026                 │  Type    Dates        Status      │
│                                  │  ────────────────────────────────  │
│  ✅ Marked Present on 2026-02-16 │  Sick    Feb 15-17   Pending     │
│     Feb 16, 2026                 │  Casual  Jan 10-12   Approved    │
│                                  │  Annual  Dec 20-25   Approved    │
│  ⭐ Performance rating: 8/10     │                                   │
│     Mar 31, 2026                 │  [View All Leaves]                │
│                                  │                                   │
├──────────────────────────────────┴───────────────────────────────────┤
│                                                                      │
│  ⭐ Latest Performance Review                    📊 Quick Stats      │
│  ┌────────────────────────────────────────┐    ┌─────────────────┐ │
│  │  ⭐     Period: Jan-Mar 2026           │    │ 📅 Attendance: 31│ │
│  │  8/10   Evaluated By: Manager Name     │    │ ⭐ Performance: 5│ │
│  │         Date: March 31, 2026           │    │ 📅 Leaves: 8    │ │
│  │         Comments: Excellent work!      │    │ ⚠️ Complaints: 0│ │
│  │                                        │    │                 │ │
│  │  [View All Performance Reviews]        │    │ Leave Status:   │ │
│  └────────────────────────────────────────┘    │ Approved: 5     │ │
│                                                 │ Pending: 2      │ │
│                                                 │ Rejected: 1     │ │
│                                                 └─────────────────┘ │
└─────────────────────────────────────────────────────────────────────┘
```

## Color Scheme

### Quick Stats Cards
```
┌─────────────┐  ┌─────────────┐  ┌─────────────┐  ┌─────────────┐
│ BLUE        │  │ GREEN       │  │ YELLOW      │  │ CYAN        │
│ #2563eb     │  │ #10b981     │  │ #f59e0b     │  │ #06b6d4     │
│ Attendance  │  │ Performance │  │ Pending     │  │ Overall     │
└─────────────┘  └─────────────┘  └─────────────┘  └─────────────┘
```

### Card Headers
```
Primary (Blue):    #2563eb  Personal Information
Success (Green):   #10b981  Evaluation Score
Info (Cyan):       #06b6d4  Attendance Summary
Purple Gradient:   #667eea  Promotion Eligibility
Secondary (Gray):  #6c757d  Recent Activities
Primary (Blue):    #2563eb  Leave Applications
Warning (Yellow):  #f59e0b  Performance Review
Dark (Black):      #1e293b  Quick Stats
```

## Icon Legend

### Status Icons
```
✅ Present       - Green check circle
❌ Absent        - Red X circle
📅 Leave         - Yellow calendar
⏰ Half Day      - Blue clock
⭐ Performance   - Yellow star
📊 Statistics    - Bar chart
🏆 Score         - Trophy
⬆️ Promotion     - Up arrow
🕐 Activities    - Clock
👤 Profile       - Person
📅 Calendar      - Calendar
⚠️ Warning       - Triangle
```

### Action Icons
```
➕ Add/Apply     - Plus circle
📋 List          - List view
👁️ View          - Eye
✏️ Edit          - Pencil
🗑️ Delete        - Trash
```

## Component Breakdown

### 1. Quick Stats (Top Row)
```
┌─────────────────────────────────────────────────────────────┐
│  [Icon]  71.7%        [Icon]  8.5/10                        │
│          Attendance            Avg Performance              │
│          This Month            Overall Rating               │
│                                                             │
│  [Icon]  2            [Icon]  66.67                         │
│          Pending               Overall Score                │
│          Leaves                Out of 100                   │
└─────────────────────────────────────────────────────────────┘
```

### 2. Personal Information Card
```
┌─────────────────────────────────────────────────────────────┐
│  👤 Personal Information                                     │
├─────────────────────────────────────────────────────────────┤
│  ┌────────┐                                                 │
│  │        │  # Employee ID:    CS001                        │
│  │ Photo  │  👤 Name:          John Doe                     │
│  │        │  🏢 Department:    IT                           │
│  └────────┘  💼 Designation:   Officer                      │
│              📅 Joining Date:  February 10, 2026            │
└─────────────────────────────────────────────────────────────┘
```

### 3. Evaluation Score Card
```
┌─────────────────────────────────────────────────────────────┐
│  📊 Evaluation Score Breakdown                               │
├─────────────────────────────────────────────────────────────┤
│                    66.67                                     │
│                  Out of 100                                  │
│                                                             │
│  📅 Attendance              71.67%                          │
│  ████████████░░░░░░░░                                       │
│                                                             │
│  ⭐ Performance             77.67%                          │
│  ███████████████░░░░░                                       │
│                                                             │
│  ⚠️ Complaints              0.00                            │
│  ░░░░░░░░░░░░░░░░░░░░                                       │
└─────────────────────────────────────────────────────────────┘
```

### 4. Attendance Summary Card
```
┌─────────────────────────────────────────────────────────────┐
│  📅 Attendance Summary (Last 30 Days)                        │
├─────────────────────────────────────────────────────────────┤
│         31                    70.97%                         │
│     Total Days            Attendance Rate                    │
│                                                             │
│  ┌─────────┐  ┌─────────┐  ┌─────────┐  ┌─────────┐       │
│  │ ✅ 22   │  │ ❌ 5    │  │ 📅 4    │  │ ⏰ 0    │       │
│  │ Present │  │ Absent  │  │ Leave   │  │ Half Day│       │
│  └─────────┘  └─────────┘  └─────────┘  └─────────┘       │
│                                                             │
│  [View All Attendance]                                      │
└─────────────────────────────────────────────────────────────┘
```

### 5. Promotion Eligibility Card
```
┌─────────────────────────────────────────────────────────────┐
│  ⬆️ Promotion Eligibility                                    │
├─────────────────────────────────────────────────────────────┤
│  ⚠️  Not Eligible Yet                                       │
│      Minimum 3 years of service required                    │
│                                                             │
│  Promotion Criteria:                                        │
│  ✓ Service Years: Minimum 3 years required                 │
│  ✓ Performance: Average rating above 7/10                   │
│  ✓ Attendance: Above 80%                                    │
│  ✓ Complaints: Less than 3 pending                          │
└─────────────────────────────────────────────────────────────┘
```

### 6. Recent Activities Card
```
┌─────────────────────────────────────────────────────────────┐
│  🕐 Recent Activities                                        │
├─────────────────────────────────────────────────────────────┤
│  ✅  Marked Present on 2026-02-17                           │
│      🕐 Feb 17, 2026                                        │
│                                                             │
│  ✅  Marked Present on 2026-02-16                           │
│      🕐 Feb 16, 2026                                        │
│                                                             │
│  ⭐  Performance rating: 8/10                               │
│      🕐 Mar 31, 2026                                        │
└─────────────────────────────────────────────────────────────┘
```

### 7. Leave Applications Card
```
┌─────────────────────────────────────────────────────────────┐
│  📅 My Leave Applications                        [+ Apply]   │
├─────────────────────────────────────────────────────────────┤
│  Type      Dates           Status                           │
│  ────────────────────────────────────────────────────────   │
│  Sick      Feb 15-17       [Pending]                        │
│            3 days                                           │
│                                                             │
│  Casual    Jan 10-12       [Approved]                       │
│            3 days                                           │
│                                                             │
│  [View All Leaves]                                          │
└─────────────────────────────────────────────────────────────┘
```

### 8. Performance Review Card
```
┌─────────────────────────────────────────────────────────────┐
│  ⭐ Latest Performance Review                                │
├─────────────────────────────────────────────────────────────┤
│   ⭐      Period:        Jan-Mar 2026                       │
│   8/10    Evaluated By:  Manager Name                       │
│           Date:          March 31, 2026                     │
│           Comments:      Excellent work!                    │
│                                                             │
│  [View All Performance Reviews]                             │
└─────────────────────────────────────────────────────────────┘
```

### 9. Quick Stats Sidebar
```
┌─────────────────────────────────────┐
│  📊 Quick Stats                      │
├─────────────────────────────────────┤
│  📅 Total Attendance        31      │
│  ⭐ Performance Reviews     5       │
│  📅 Leave Applications      8       │
│  ⚠️ Complaints              0       │
│                                     │
│  Leave Status                       │
│  Approved:  5                       │
│  Pending:   2                       │
│  Rejected:  1                       │
└─────────────────────────────────────┘
```

## Responsive Breakpoints

### Desktop (>992px)
- 4-column quick stats
- 2-column main layout
- 8-4 split for performance/stats

### Tablet (768px - 992px)
- 2-column quick stats
- 2-column main layout
- Full-width cards

### Mobile (<768px)
- Single column
- Stacked cards
- Full-width elements

## Status Badge Colors

```
Approved:  [Green]   #10b981
Pending:   [Yellow]  #f59e0b
Rejected:  [Red]     #ef4444
Present:   [Green]   #10b981
Absent:    [Red]     #ef4444
Leave:     [Yellow]  #f59e0b
Half Day:  [Blue]    #06b6d4
```

## Progress Bar Colors

```
Attendance:   Blue    #2563eb
Performance:  Yellow  #f59e0b
Complaints:   Red     #ef4444
```

## Card Shadow Effects

```
Default:  0 4px 6px rgba(0,0,0,0.1)
Hover:    0 10px 15px rgba(0,0,0,0.1)
Stat:     0 4px 6px rgba(0,0,0,0.1)
```

## Typography

```
Page Title:      2rem (32px) Bold
Card Title:      1.25rem (20px) Semi-bold
Stat Number:     2.5rem (40px) Bold
Body Text:       1rem (16px) Regular
Small Text:      0.875rem (14px) Regular
Badge Text:      0.8rem (12.8px) Semi-bold
```

## Spacing

```
Section Gap:     1.5rem (24px)
Card Padding:    1.5rem (24px)
Element Gap:     1rem (16px)
Small Gap:       0.5rem (8px)
```

---
**Visual Guide Version**: 1.0
**Last Updated**: February 17, 2026
