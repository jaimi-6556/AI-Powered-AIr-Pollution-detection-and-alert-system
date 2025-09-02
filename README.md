# 🌫️ AI-Powered Air Pollution Detection & Alert System 🚨

A React + Vite web application that predicts **Air Quality Index (AQI)** using machine learning and provides real-time visualization, insights, and alerts for public health awareness.  

---

## 📌 Features

✅ Interactive **dashboard** with pollutant selection (PM2.5, PM10, NO₂, CO, Ozone)  
✅ **Custom date range** support for predictions  
✅ **Charts & Graphs** (Pollutant levels and AQI trends)  
✅ **Dynamic AQI classification** (Good, Moderate, Unhealthy, Hazardous, etc.)  
✅ **Alerts system** to notify when AQI crosses hazardous levels  
✅ Built with **React, Vite, TailwindCSS, Shadcn UI, and Recharts**  

---

## 🛠️ Tech Stack

- **Frontend:** React + Vite  
- **UI Components:** TailwindCSS + Shadcn UI  
- **Charts:** Recharts  
- **Icons:** Lucide-react  
- **Deployment:** GitHub Pages / Vercel / Netlify  

---

## 🚀 Getting Started

### 1. Clone the repo
```bash
git clone https://github.com/your-username/aqi-dashboard.git
cd aqi-dashboard
2. Install dependencies
bash
Copy code
npm install
3. Setup TailwindCSS (if not already configured)
bash
Copy code
npm install -D tailwindcss postcss autoprefixer
npx tailwindcss init -p
Update tailwind.config.js:

js
Copy code
export default {
  content: ["./index.html", "./src/**/*.{js,ts,jsx,tsx}"],
  theme: { extend: {} },
  plugins: [],
}
Add Tailwind to index.css:

css
Copy code
@tailwind base;
@tailwind components;
@tailwind utilities;
4. Run the development server
bash
Copy code
npm run dev
Your app will be running at http://localhost:5173

📊 Dashboard Preview
Pollutant levels chart 📈

Predicted AQI chart 📉

Data table with predictions 📑

Real-time alerts 🚨

📂 Project Structure
csharp
Copy code
aqi-dashboard/
│── src/
│   ├── App.jsx          # Main App Component
│   ├── gui.jsx          # Dashboard UI
│   ├── index.css        # Tailwind styles
│   ├── main.jsx         # Entry point
│── public/              # Static assets
│── components.json      # Shadcn UI config
│── package.json
│── tailwind.config.js
📝 To-Do / Future Improvements
✅ Integrate live AQI data from APIs (e.g., OpenAQ, AirVisual)

✅ Add authentication & role-based access (Admin/User)

✅ Deploy on Vercel / Netlify

✅ Mobile responsive design

