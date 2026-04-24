# Phase 5 - Pilot Deployment

Project: Telegram Group QR Attendance  
Phase Window: June 8 - June 21, 2026  
Status: In Progress (Started Early)

## 1. Goal

Run pilot classes with measurable outcomes and fast feedback loops.

## 2. Implemented for Pilot Operations

- Added admin command: `/pilot_report [days]`
- Added API endpoint: `GET /pilot/classes/{group_id}/metrics?days=14`
- Pilot metrics include:
- total sessions
- closed sessions
- total check-ins
- present/late/rejected/manual-override counts
- unique student count
- success and rejection rates

## 3. Pilot Usage Flow

1. Teacher runs normal attendance sessions in class group.
2. System auto-posts summary and `.xlsx` after session close.
3. Group admin runs `/pilot_report` to monitor class performance trend.
4. Operations team can pull metrics from pilot API endpoint.
5. Team reviews rejection causes and updates policy/settings quickly.

## 4. Suggested Pilot KPIs

- Session completion rate
- Check-in success rate (`present + late + manual_override`)
- Rejection rate
- Average unique student participation per class

## 5. Remaining Pilot Work

- Run live pilot in 1-2 classes
- Collect teacher feedback after each session
- Track top 3 rejection reasons and apply fixes
- Create go/no-go recommendation for Phase 6 launch
