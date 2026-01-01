from docx import Document
from docx.shared import Inches, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.style import WD_STYLE_TYPE
from docx.enum.table import WD_TABLE_ALIGNMENT
from datetime import datetime

# Create document
doc = Document()

# Set up styles
style = doc.styles['Normal']
font = style.font
font.name = 'Calibri'
font.size = Pt(11)

# Title
title = doc.add_heading('0PTION23', 0)
title.alignment = WD_ALIGN_PARAGRAPH.CENTER

subtitle = doc.add_paragraph('Congressional Trading Intelligence Platform')
subtitle.alignment = WD_ALIGN_PARAGRAPH.CENTER
subtitle.runs[0].font.size = Pt(16)
subtitle.runs[0].font.italic = True

# Document info
doc.add_paragraph()
info = doc.add_paragraph()
info.alignment = WD_ALIGN_PARAGRAPH.CENTER
info.add_run('Architecture Design Document\n').bold = True
info.add_run(f'Version 1.0 | {datetime.now().strftime("%B %d, %Y")}\n')
info.add_run('Confidential')

doc.add_page_break()

# Table of Contents
doc.add_heading('Table of Contents', level=1)
toc_items = [
    '1. Executive Summary',
    '2. System Overview',
    '3. Technology Stack',
    '4. System Architecture',
    '5. Database Design',
    '6. API Architecture',
    '7. Frontend Architecture',
    '8. Data Flow & Integration',
    '9. Security Architecture',
    '10. Deployment Architecture',
    '11. Monetization Strategy',
    '12. Future Roadmap',
    'Appendix A: API Reference',
    'Appendix B: Database Schema',
]
for item in toc_items:
    p = doc.add_paragraph(item)
    p.paragraph_format.left_indent = Inches(0.5)

doc.add_page_break()

# 1. Executive Summary
doc.add_heading('1. Executive Summary', level=1)
doc.add_paragraph(
    '0ption23 is a real-time congressional trading intelligence platform that provides '
    'retail investors with unprecedented access to stock trades made by U.S. Congress members. '
    'The platform aggregates, analyzes, and presents congressional trading data in an intuitive, '
    'actionable format, enabling users to make informed investment decisions based on the trading '
    'patterns of elected officials.'
)

doc.add_heading('1.1 Problem Statement', level=2)
doc.add_paragraph(
    'Members of Congress have access to non-public information that may influence their trading '
    'decisions. While the STOCK Act requires disclosure of these trades, the data is often '
    'difficult to access and analyze. 0ption23 solves this by providing a centralized, '
    'user-friendly platform for tracking congressional trades in real-time.'
)

doc.add_heading('1.2 Solution', level=2)
doc.add_paragraph(
    '0ption23 aggregates congressional trading data from official sources via the QuiverQuant API, '
    'processes and enriches this data, and presents it through an intuitive dashboard. Users can '
    'filter trades by politician, party, sector, and transaction type, set up custom alerts, '
    'and access educational resources about trading.'
)

doc.add_heading('1.3 Key Features', level=2)
features = [
    'Real-time congressional trade tracking (Senate & House)',
    'Advanced filtering by politician, ticker, party, and transaction type',
    'Interactive sector breakdown with drill-down capabilities',
    'Custom alert system for specific politicians or stocks',
    'Trading education resources with external references',
    'User feedback system with admin dashboard',
    'Responsive design for desktop and mobile',
]
for feature in features:
    doc.add_paragraph(feature, style='List Bullet')

doc.add_page_break()

# 2. System Overview
doc.add_heading('2. System Overview', level=1)

doc.add_heading('2.1 High-Level Architecture', level=2)
doc.add_paragraph(
    'The application follows a modern three-tier architecture pattern consisting of:'
)
tiers = [
    ('Presentation Tier', 'React.js single-page application (SPA) with Tailwind CSS'),
    ('Application Tier', 'FastAPI Python backend with RESTful API endpoints'),
    ('Data Tier', 'MongoDB NoSQL database for flexible document storage'),
]
for tier, desc in tiers:
    p = doc.add_paragraph()
    p.add_run(f'{tier}: ').bold = True
    p.add_run(desc)

doc.add_heading('2.2 System Context Diagram', level=2)
doc.add_paragraph(
    'The system interacts with the following external entities:\n'
    '• End Users - Access the platform via web browsers\n'
    '• QuiverQuant API - Provides congressional trading data\n'
    '• Yahoo Finance - External links for stock details\n'
    '• Investopedia - Educational content links\n'
    '• UI Avatars API - Generates politician profile images'
)

doc.add_page_break()

# 3. Technology Stack
doc.add_heading('3. Technology Stack', level=1)

doc.add_heading('3.1 Frontend Technologies', level=2)
table = doc.add_table(rows=1, cols=3)
table.style = 'Table Grid'
hdr_cells = table.rows[0].cells
hdr_cells[0].text = 'Technology'
hdr_cells[1].text = 'Version'
hdr_cells[2].text = 'Purpose'
for cell in hdr_cells:
    cell.paragraphs[0].runs[0].bold = True

frontend_tech = [
    ('React.js', '18.x', 'UI component library and SPA framework'),
    ('React Router', '6.x', 'Client-side routing'),
    ('Tailwind CSS', '3.x', 'Utility-first CSS framework'),
    ('Recharts', '2.x', 'Data visualization (charts, graphs)'),
    ('Framer Motion', '10.x', 'Animation library'),
    ('Lucide React', '0.x', 'Icon library'),
    ('Axios', '1.x', 'HTTP client for API calls'),
    ('Sonner', '1.x', 'Toast notifications'),
]
for tech, ver, purpose in frontend_tech:
    row_cells = table.add_row().cells
    row_cells[0].text = tech
    row_cells[1].text = ver
    row_cells[2].text = purpose

doc.add_paragraph()
doc.add_heading('3.2 Backend Technologies', level=2)
table2 = doc.add_table(rows=1, cols=3)
table2.style = 'Table Grid'
hdr_cells = table2.rows[0].cells
hdr_cells[0].text = 'Technology'
hdr_cells[1].text = 'Version'
hdr_cells[2].text = 'Purpose'
for cell in hdr_cells:
    cell.paragraphs[0].runs[0].bold = True

backend_tech = [
    ('Python', '3.11+', 'Primary programming language'),
    ('FastAPI', '0.100+', 'High-performance async web framework'),
    ('Uvicorn', '0.x', 'ASGI server'),
    ('Motor', '3.x', 'Async MongoDB driver'),
    ('Pydantic', '2.x', 'Data validation and serialization'),
    ('AIOHTTP', '3.x', 'Async HTTP client for external APIs'),
    ('Python-dotenv', '1.x', 'Environment variable management'),
]
for tech, ver, purpose in backend_tech:
    row_cells = table2.add_row().cells
    row_cells[0].text = tech
    row_cells[1].text = ver
    row_cells[2].text = purpose

doc.add_paragraph()
doc.add_heading('3.3 Database & Infrastructure', level=2)
table3 = doc.add_table(rows=1, cols=3)
table3.style = 'Table Grid'
hdr_cells = table3.rows[0].cells
hdr_cells[0].text = 'Technology'
hdr_cells[1].text = 'Version'
hdr_cells[2].text = 'Purpose'
for cell in hdr_cells:
    cell.paragraphs[0].runs[0].bold = True

infra_tech = [
    ('MongoDB', '6.x', 'NoSQL document database'),
    ('Kubernetes', 'Latest', 'Container orchestration'),
    ('Supervisor', '4.x', 'Process management'),
    ('Nginx', 'Latest', 'Reverse proxy and ingress'),
]
for tech, ver, purpose in infra_tech:
    row_cells = table3.add_row().cells
    row_cells[0].text = tech
    row_cells[1].text = ver
    row_cells[2].text = purpose

doc.add_page_break()

# 4. System Architecture
doc.add_heading('4. System Architecture', level=1)

doc.add_heading('4.1 Component Architecture', level=2)
doc.add_paragraph(
    'The application is organized into distinct components with clear responsibilities:'
)

components = [
    ('Frontend Application', '/app/frontend/', 
     'React SPA handling all user interactions, data visualization, and client-side routing.'),
    ('Backend API Server', '/app/backend/', 
     'FastAPI application providing RESTful endpoints, business logic, and data aggregation.'),
    ('Database Layer', 'MongoDB', 
     'Persistent storage for trades, alerts, feedback, and application state.'),
    ('Background Services', 'Async Tasks', 
     'Scheduled data synchronization with QuiverQuant API every 30 minutes.'),
]

for name, location, desc in components:
    p = doc.add_paragraph()
    p.add_run(f'{name} ({location})\n').bold = True
    p.add_run(desc)

doc.add_heading('4.2 Directory Structure', level=2)
structure = '''
/app/
├── backend/
│   ├── .env                 # Environment variables
│   ├── server.py            # Main FastAPI application
│   ├── requirements.txt     # Python dependencies
│   └── tests/               # Backend test files
├── frontend/
│   ├── public/
│   │   ├── index.html       # HTML entry point
│   │   └── option23_logo.png
│   ├── src/
│   │   ├── components/      # Reusable UI components
│   │   │   └── Navigation.js
│   │   ├── pages/           # Page components
│   │   │   ├── LandingPage.js
│   │   │   ├── Dashboard.js
│   │   │   ├── AdminDashboard.js
│   │   │   ├── PoliticianDetail.js
│   │   │   └── StockDetail.js
│   │   ├── services/        # API service layer
│   │   │   ├── api.js
│   │   │   └── alertsAPI.js
│   │   ├── App.js           # Root component with routing
│   │   ├── App.css          # Global styles
│   │   └── index.css        # Tailwind imports
│   └── package.json         # Node dependencies
'''
doc.add_paragraph(structure, style='No Spacing')

doc.add_page_break()

# 5. Database Design
doc.add_heading('5. Database Design', level=1)

doc.add_heading('5.1 Database Overview', level=2)
doc.add_paragraph(
    'The application uses MongoDB, a document-oriented NoSQL database, chosen for its '
    'flexibility in handling varying data structures from external APIs and its excellent '
    'performance for read-heavy workloads.'
)

doc.add_heading('5.2 Collections Schema', level=2)

# Trades Collection
doc.add_heading('5.2.1 trades Collection', level=3)
doc.add_paragraph('Stores congressional trading data synchronized from QuiverQuant API.')
trades_schema = '''
{
  "politician_name": String,      // "Nancy Pelosi"
  "politician_party": String,     // "Democrat Representatives CA"
  "ticker": String,               // "NVDA"
  "company_name": String,         // "NVIDIA Corporation"
  "transaction_date": String,     // "2024-12-15"
  "filing_date": String,          // "2024-12-20"
  "transaction_type": String,     // "buy" | "sell" | "exchange"
  "amount": String,               // "$1,001 - $15,000"
  "owner": String,                // "Self" | "Spouse"
  "price": Number,                // 0.0
  "synced_at": String,            // ISO 8601 timestamp
  "source": String                // "quiverquant"
}
'''
doc.add_paragraph(trades_schema, style='No Spacing')

# Alerts Collection
doc.add_heading('5.2.2 alerts Collection', level=3)
doc.add_paragraph('Stores user-defined alert configurations.')
alerts_schema = '''
{
  "type": String,                 // "politician" | "ticker"
  "value": String,                // "Nancy Pelosi" | "NVDA"
  "created_at": String            // ISO 8601 timestamp
}
'''
doc.add_paragraph(alerts_schema, style='No Spacing')

# Feedback Collection
doc.add_heading('5.2.3 feedback Collection', level=3)
doc.add_paragraph('Stores user feedback submissions.')
feedback_schema = '''
{
  "message": String,              // Feedback text
  "email": String | null,         // Optional email
  "submitted_at": String,         // ISO 8601 timestamp
  "status": String                // "new" | "reviewed" | "resolved"
}
'''
doc.add_paragraph(feedback_schema, style='No Spacing')

doc.add_heading('5.3 Indexes', level=2)
indexes = [
    ('trades.politician_name', 'Optimize politician filter queries'),
    ('trades.ticker', 'Optimize ticker filter queries'),
    ('trades.transaction_type', 'Optimize buy/sell filter queries'),
    ('trades.transaction_date', 'Optimize date sorting'),
    ('alerts.type', 'Optimize alert matching'),
    ('feedback.submitted_at', 'Optimize admin dashboard sorting'),
]
table4 = doc.add_table(rows=1, cols=2)
table4.style = 'Table Grid'
hdr_cells = table4.rows[0].cells
hdr_cells[0].text = 'Index'
hdr_cells[1].text = 'Purpose'
for cell in hdr_cells:
    cell.paragraphs[0].runs[0].bold = True
for idx, purpose in indexes:
    row_cells = table4.add_row().cells
    row_cells[0].text = idx
    row_cells[1].text = purpose

doc.add_page_break()

# 6. API Architecture
doc.add_heading('6. API Architecture', level=1)

doc.add_heading('6.1 API Design Principles', level=2)
principles = [
    'RESTful design with consistent resource naming',
    'JSON request/response format',
    'Proper HTTP status codes (200, 201, 400, 404, 500)',
    'Query parameter filtering for list endpoints',
    'Async/await for non-blocking I/O operations',
]
for p in principles:
    doc.add_paragraph(p, style='List Bullet')

doc.add_heading('6.2 API Endpoints Summary', level=2)

endpoints = [
    ('GET', '/api/health', 'Health check endpoint'),
    ('GET', '/api/trades', 'List trades with filters (politician, ticker, party, type)'),
    ('GET', '/api/statistics', 'Aggregate trading statistics'),
    ('GET', '/api/politicians', 'List politicians with trade counts'),
    ('GET', '/api/stocks/trending', 'Most traded stocks by Congress'),
    ('POST', '/api/refresh-trades', 'Force sync from QuiverQuant API'),
    ('GET', '/api/alerts', 'List all alerts'),
    ('POST', '/api/alerts', 'Create new alert'),
    ('DELETE', '/api/alerts/{id}', 'Delete an alert'),
    ('GET', '/api/alerts/triggered', 'List triggered alerts'),
    ('GET', '/api/feedback', 'List all feedback (admin)'),
    ('POST', '/api/feedback', 'Submit user feedback'),
    ('PATCH', '/api/feedback/{id}', 'Update feedback status'),
    ('DELETE', '/api/feedback/{id}', 'Delete feedback'),
]

table5 = doc.add_table(rows=1, cols=3)
table5.style = 'Table Grid'
hdr_cells = table5.rows[0].cells
hdr_cells[0].text = 'Method'
hdr_cells[1].text = 'Endpoint'
hdr_cells[2].text = 'Description'
for cell in hdr_cells:
    cell.paragraphs[0].runs[0].bold = True
for method, endpoint, desc in endpoints:
    row_cells = table5.add_row().cells
    row_cells[0].text = method
    row_cells[1].text = endpoint
    row_cells[2].text = desc

doc.add_heading('6.3 Request/Response Examples', level=2)

doc.add_heading('GET /api/trades', level=3)
doc.add_paragraph('Query Parameters: politician, ticker, party, transaction_type, limit')
trades_response = '''
Response (200 OK):
{
  "trades": [
    {
      "politician_name": "Nancy Pelosi",
      "politician_party": "Democrat Representatives CA",
      "ticker": "NVDA",
      "transaction_type": "buy",
      "amount": "$1,001 - $15,000",
      "transaction_date": "2024-12-15",
      "source": "quiverquant"
    }
  ],
  "count": 1
}
'''
doc.add_paragraph(trades_response, style='No Spacing')

doc.add_page_break()

# 7. Frontend Architecture
doc.add_heading('7. Frontend Architecture', level=1)

doc.add_heading('7.1 Component Hierarchy', level=2)
hierarchy = '''
App.js (Root)
├── LandingPage.js         # Marketing/conversion page
├── Navigation.js          # Top navigation bar
├── Dashboard.js           # Main application dashboard
│   ├── Statistics Cards   # Trade metrics
│   ├── Filter Controls    # Ticker, politician, party filters
│   ├── Live Trades Feed   # Real-time trade list
│   ├── Sector Breakdown   # Interactive pie chart
│   ├── Charts Section     # Buy/Sell trends, Market overview
│   ├── Trading Education  # Educational content with links
│   ├── Feedback Form      # User feedback submission
│   └── Sidebar            # Trending stocks, platforms, podcasts
├── AdminDashboard.js      # Password-protected admin panel
├── PoliticianDetail.js    # Individual politician view
└── StockDetail.js         # Individual stock view
'''
doc.add_paragraph(hierarchy, style='No Spacing')

doc.add_heading('7.2 State Management', level=2)
doc.add_paragraph(
    'The application uses React\'s built-in useState and useEffect hooks for state management. '
    'Key state includes:'
)
state_items = [
    'trades[] - Array of congressional trades from API',
    'statistics{} - Aggregate metrics (total trades, buy/sell counts)',
    'filters{} - Current filter selections (ticker, politician, party)',
    'allPoliticians[] - List of politicians for dropdown',
    'trendingStocks[] - Most traded stocks',
    'alerts[] - User alert configurations',
    'feedback[] - Admin feedback list',
]
for item in state_items:
    doc.add_paragraph(item, style='List Bullet')

doc.add_heading('7.3 Routing Configuration', level=2)
routes = [
    ('/', 'LandingPage', 'Public marketing page'),
    ('/dashboard', 'Dashboard', 'Main application (protected*)'),
    ('/admin', 'AdminDashboard', 'Password-protected admin panel'),
    ('/politician/:name', 'PoliticianDetail', 'Politician profile'),
    ('/stock/:ticker', 'StockDetail', 'Stock details'),
]
table6 = doc.add_table(rows=1, cols=3)
table6.style = 'Table Grid'
hdr_cells = table6.rows[0].cells
hdr_cells[0].text = 'Path'
hdr_cells[1].text = 'Component'
hdr_cells[2].text = 'Description'
for cell in hdr_cells:
    cell.paragraphs[0].runs[0].bold = True
for path, comp, desc in routes:
    row_cells = table6.add_row().cells
    row_cells[0].text = path
    row_cells[1].text = comp
    row_cells[2].text = desc

doc.add_paragraph('\n* Dashboard will be protected after authentication implementation')

doc.add_page_break()

# 8. Data Flow & Integration
doc.add_heading('8. Data Flow & Integration', level=1)

doc.add_heading('8.1 External Data Integration', level=2)

doc.add_heading('8.1.1 QuiverQuant API', level=3)
doc.add_paragraph('Primary data source for congressional trading information.')
quiver_details = [
    ('Endpoint', 'https://api.quiverquant.com/beta/live/congresstrading'),
    ('Authentication', 'Token-based (Authorization header)'),
    ('Data Format', 'JSON array of trade objects'),
    ('Sync Frequency', 'Every 30 minutes (background task)'),
    ('Rate Limits', 'Based on subscription tier'),
]
for label, value in quiver_details:
    p = doc.add_paragraph()
    p.add_run(f'{label}: ').bold = True
    p.add_run(value)

doc.add_heading('8.1.2 Data Transformation', level=3)
doc.add_paragraph('Raw QuiverQuant data is transformed before storage:')
transformations = [
    'Party codes (D/R) expanded to full names (Democrat/Republican)',
    'Chamber information extracted and formatted',
    'Transaction types normalized (Purchase → buy, Sale → sell)',
    'Amount ranges preserved as-is from source',
    'Timestamps converted to ISO 8601 format',
]
for t in transformations:
    doc.add_paragraph(t, style='List Bullet')

doc.add_heading('8.2 Data Flow Diagram', level=2)
flow = '''
┌─────────────┐     ┌─────────────┐     ┌─────────────┐
│ QuiverQuant │────>│   Backend   │────>│   MongoDB   │
│     API     │     │   (FastAPI) │     │  Database   │
└─────────────┘     └─────────────┘     └─────────────┘
                           │
                           │ REST API
                           ▼
                    ┌─────────────┐
                    │  Frontend   │
                    │   (React)   │
                    └─────────────┘
                           │
                           ▼
                    ┌─────────────┐
                    │  End User   │
                    │  (Browser)  │
                    └─────────────┘
'''
doc.add_paragraph(flow, style='No Spacing')

doc.add_page_break()

# 9. Security Architecture
doc.add_heading('9. Security Architecture', level=1)

doc.add_heading('9.1 Current Security Measures', level=2)
current_security = [
    ('CORS Configuration', 'Configured to allow specific origins'),
    ('Environment Variables', 'Sensitive data stored in .env files, not in code'),
    ('Admin Password Protection', 'Client-side password gate for /admin route'),
    ('Input Validation', 'Pydantic models validate all API inputs'),
    ('External Link Safety', 'rel="noopener noreferrer" on all external links'),
]
for measure, desc in current_security:
    p = doc.add_paragraph()
    p.add_run(f'{measure}: ').bold = True
    p.add_run(desc)

doc.add_heading('9.2 Planned Security Enhancements', level=2)
planned_security = [
    ('JWT Authentication', 'Token-based user authentication'),
    ('Password Hashing', 'bcrypt for secure password storage'),
    ('Rate Limiting', 'Prevent API abuse'),
    ('HTTPS Enforcement', 'SSL/TLS encryption in production'),
    ('Server-side Admin Auth', 'Move admin auth to backend'),
]
for measure, desc in planned_security:
    p = doc.add_paragraph()
    p.add_run(f'{measure}: ').bold = True
    p.add_run(desc)

doc.add_heading('9.3 API Keys & Credentials', level=2)
credentials = [
    ('QUIVER_API_KEY', 'QuiverQuant congressional trading data'),
    ('MONGO_URL', 'MongoDB connection string'),
    ('JWT_SECRET', 'Token signing secret (for auth)'),
    ('STRIPE_API_KEY', 'Payment processing (planned)'),
]
table7 = doc.add_table(rows=1, cols=2)
table7.style = 'Table Grid'
hdr_cells = table7.rows[0].cells
hdr_cells[0].text = 'Variable'
hdr_cells[1].text = 'Purpose'
for cell in hdr_cells:
    cell.paragraphs[0].runs[0].bold = True
for var, purpose in credentials:
    row_cells = table7.add_row().cells
    row_cells[0].text = var
    row_cells[1].text = purpose

doc.add_page_break()

# 10. Deployment Architecture
doc.add_heading('10. Deployment Architecture', level=1)

doc.add_heading('10.1 Infrastructure Overview', level=2)
doc.add_paragraph(
    'The application is deployed on a Kubernetes cluster with the following configuration:'
)
infra_items = [
    'Containerized frontend and backend services',
    'Nginx ingress controller for routing',
    'Supervisor for process management',
    'MongoDB instance for data persistence',
    'Hot reload enabled for development',
]
for item in infra_items:
    doc.add_paragraph(item, style='List Bullet')

doc.add_heading('10.2 Service Configuration', level=2)
services = [
    ('Frontend', '3000', 'React development server'),
    ('Backend', '8001', 'FastAPI/Uvicorn'),
    ('MongoDB', '27017', 'Database'),
]
table8 = doc.add_table(rows=1, cols=3)
table8.style = 'Table Grid'
hdr_cells = table8.rows[0].cells
hdr_cells[0].text = 'Service'
hdr_cells[1].text = 'Port'
hdr_cells[2].text = 'Description'
for cell in hdr_cells:
    cell.paragraphs[0].runs[0].bold = True
for service, port, desc in services:
    row_cells = table8.add_row().cells
    row_cells[0].text = service
    row_cells[1].text = port
    row_cells[2].text = desc

doc.add_heading('10.3 URL Routing', level=2)
doc.add_paragraph(
    'Kubernetes ingress routes requests based on path prefix:\n'
    '• /api/* → Backend service (port 8001)\n'
    '• /* → Frontend service (port 3000)'
)

doc.add_page_break()

# 11. Monetization Strategy
doc.add_heading('11. Monetization Strategy', level=1)

doc.add_heading('11.1 Recommended Model: Freemium', level=2)
doc.add_paragraph(
    'A freemium model balances user acquisition with revenue generation:'
)

tiers_table = doc.add_table(rows=1, cols=3)
tiers_table.style = 'Table Grid'
hdr_cells = tiers_table.rows[0].cells
hdr_cells[0].text = 'Tier'
hdr_cells[1].text = 'Price'
hdr_cells[2].text = 'Features'
for cell in hdr_cells:
    cell.paragraphs[0].runs[0].bold = True

tiers = [
    ('Free', '$0/month', 'Last 7 days of trades, basic filters, 20 trades/page'),
    ('Pro', '$8.99/month', 'Full history, advanced filters, alerts, data export'),
    ('Enterprise', '$49.99/month', 'Everything + team accounts, API access, priority support'),
]
for tier, price, features in tiers:
    row_cells = tiers_table.add_row().cells
    row_cells[0].text = tier
    row_cells[1].text = price
    row_cells[2].text = features

doc.add_heading('11.2 Implementation Requirements', level=2)
requirements = [
    ('User Authentication', 'Email/password registration and login'),
    ('Stripe Integration', 'Payment processing for subscriptions'),
    ('Subscription Management', 'Upgrade, downgrade, cancel flows'),
    ('Protected Routes', 'Gate premium features behind auth'),
    ('Admin Backdoor', 'Free access for platform owner'),
]
for req, desc in requirements:
    p = doc.add_paragraph()
    p.add_run(f'{req}: ').bold = True
    p.add_run(desc)

doc.add_heading('11.3 Revenue Projections', level=2)
doc.add_paragraph(
    'Conservative estimates based on 1,000 monthly active users:\n'
    '• 5% Pro conversion = 50 users × $8.99 = $449.50/month\n'
    '• 0.5% Enterprise conversion = 5 users × $49.99 = $249.95/month\n'
    '• Total MRR potential: ~$700/month at 1,000 MAU\n'
    '• At 10,000 MAU: ~$7,000/month'
)

doc.add_page_break()

# 12. Future Roadmap
doc.add_heading('12. Future Roadmap', level=1)

doc.add_heading('12.1 Phase 1: Authentication & Monetization (Next)', level=2)
phase1 = [
    'User registration and login system',
    'Stripe payment integration',
    'Subscription tier management',
    'Protected dashboard routes',
    'Admin backdoor access',
]
for item in phase1:
    doc.add_paragraph(item, style='List Bullet')

doc.add_heading('12.2 Phase 2: Enhanced Features', level=2)
phase2 = [
    'Email notifications for alerts',
    'Advanced charting and analytics',
    'Portfolio tracking integration',
    'Options trading data',
    'Historical performance analysis',
]
for item in phase2:
    doc.add_paragraph(item, style='List Bullet')

doc.add_heading('12.3 Phase 3: Scale & Optimize', level=2)
phase3 = [
    'Mobile application (React Native)',
    'Real-time WebSocket updates',
    'Machine learning trade predictions',
    'Social features (follow politicians)',
    'API for third-party developers',
]
for item in phase3:
    doc.add_paragraph(item, style='List Bullet')

doc.add_page_break()

# Appendix A
doc.add_heading('Appendix A: Complete API Reference', level=1)

api_details = [
    {
        'endpoint': 'GET /api/trades',
        'description': 'Retrieve congressional trades with optional filters',
        'params': 'politician (string), ticker (string), party (string), transaction_type (string), limit (int)',
        'response': '{"trades": [...], "count": int}'
    },
    {
        'endpoint': 'GET /api/statistics',
        'description': 'Get aggregate trading statistics',
        'params': 'None',
        'response': '{"total_trades": int, "buy_count": int, "sell_count": int, "most_active_politician": string}'
    },
    {
        'endpoint': 'GET /api/politicians',
        'description': 'List politicians with trade counts',
        'params': 'limit (int)',
        'response': '{"politicians": [...], "count": int}'
    },
    {
        'endpoint': 'GET /api/stocks/trending',
        'description': 'Get most traded stocks',
        'params': 'limit (int)',
        'response': '{"stocks": [...], "count": int}'
    },
    {
        'endpoint': 'POST /api/alerts',
        'description': 'Create a new alert',
        'params': 'Body: {"type": string, "value": string}',
        'response': '{"message": string, "alert_id": string}'
    },
    {
        'endpoint': 'POST /api/feedback',
        'description': 'Submit user feedback',
        'params': 'Body: {"message": string}',
        'response': '{"message": string, "status": string}'
    },
]

for api in api_details:
    doc.add_heading(api['endpoint'], level=2)
    doc.add_paragraph(f"Description: {api['description']}")
    doc.add_paragraph(f"Parameters: {api['params']}")
    doc.add_paragraph(f"Response: {api['response']}")

doc.add_page_break()

# Appendix B
doc.add_heading('Appendix B: Environment Variables', level=1)

env_vars = [
    ('MONGO_URL', 'mongodb://localhost:27017', 'MongoDB connection string'),
    ('DB_NAME', 'option23_db', 'Database name'),
    ('QUIVER_API_KEY', '[REDACTED]', 'QuiverQuant API authentication'),
    ('JWT_SECRET', '[REDACTED]', 'JWT token signing secret'),
    ('STRIPE_API_KEY', '[REDACTED]', 'Stripe payment processing'),
    ('REACT_APP_BACKEND_URL', 'https://...', 'Backend API URL for frontend'),
]

table9 = doc.add_table(rows=1, cols=3)
table9.style = 'Table Grid'
hdr_cells = table9.rows[0].cells
hdr_cells[0].text = 'Variable'
hdr_cells[1].text = 'Example Value'
hdr_cells[2].text = 'Description'
for cell in hdr_cells:
    cell.paragraphs[0].runs[0].bold = True
for var, example, desc in env_vars:
    row_cells = table9.add_row().cells
    row_cells[0].text = var
    row_cells[1].text = example
    row_cells[2].text = desc

# Final page
doc.add_page_break()
doc.add_heading('Document Control', level=1)

control_table = doc.add_table(rows=5, cols=2)
control_table.style = 'Table Grid'
control_data = [
    ('Document Title', '0ption23 Architecture Design Document'),
    ('Version', '1.0'),
    ('Date', datetime.now().strftime('%B %d, %Y')),
    ('Author', '0ption23 Development Team'),
    ('Status', 'Final'),
]
for i, (label, value) in enumerate(control_data):
    control_table.rows[i].cells[0].text = label
    control_table.rows[i].cells[0].paragraphs[0].runs[0].bold = True
    control_table.rows[i].cells[1].text = value

doc.add_paragraph()
doc.add_paragraph('© 2026 0ption23. All rights reserved.')

# Save document
doc.save('/app/0ption23_Architecture_Design_Document.docx')
print('Document generated successfully: /app/0ption23_Architecture_Design_Document.docx')
