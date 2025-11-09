import React, { useState, useEffect } from "react";
import { Card, CardHeader, CardTitle, CardContent } from "@/components/ui/card";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import {
  Select,
  SelectTrigger,
  SelectValue,
  SelectContent,
  SelectItem,
} from "@/components/ui/select";
import {
  LineChart,
  Line,
  XAxis,
  YAxis,
  Tooltip,
  ResponsiveContainer,
  CartesianGrid,
} from "recharts";
import { AlertCircle, CheckCircle } from "lucide-react";

// ✅ Utility to classify AQI levels
function classifyAQI(aqi) {
  if (aqi <= 50) return "Good";
  if (aqi <= 100) return "Moderate";
  if (aqi <= 150) return "Unhealthy for Sensitive Groups";
  if (aqi <= 200) return "Unhealthy";
  if (aqi <= 300) return "Very Unhealthy";
  return "Hazardous";
}

// ✅ Generate all dates between start & end
function generateDates(start, end) {
  const dates = [];
  let current = new Date(start);
  const last = new Date(end);

  while (current <= last) {
    dates.push(current.toISOString().split("T")[0]); // format YYYY-MM-DD
    current.setDate(current.getDate() + 1);
  }

  return dates;
}

export default function AQIStreamlitUI() {
  const [pollutant, setPollutant] = useState("PM2.5 (µg/m³)");
  const [startDate, setStartDate] = useState("2024-01-01");
  const [endDate, setEndDate] = useState("2024-12-31");
  const [data, setData] = useState([]);

  // ✅ Mock API fetch simulation based on chosen date range
  useEffect(() => {
    if (!startDate || !endDate) return;

    const timestamps = generateDates(startDate, endDate);

    const mockData = timestamps.map((t, i) => {
      const pollutantVal = 30 + i * 3; // mock pollutant values
      const predicted = 40 + i * 5; // mock AQI predictions
      return {
        Timestamp: t,
        pollutant: pollutantVal,
        Predicted_AQI: predicted,
        AQI_Level: classifyAQI(predicted),
      };
    });

    setData(mockData);
  }, [pollutant, startDate, endDate]);

  const alerts = data.filter((d) =>
    ["Unhealthy", "Very Unhealthy", "Hazardous"].includes(d.AQI_Level)
  );

  return (
    <div className="p-6 space-y-6">
      <h1 className="text-2xl font-bold">
        AI-Powered Air Pollution Detection & Alert System 🌫️🚨
      </h1>

      {/* Filter Controls */}
      <Card>
        <CardHeader>
          <CardTitle>Filter Options</CardTitle>
        </CardHeader>
        <CardContent className="flex gap-4 flex-wrap">
          <Select value={pollutant} onValueChange={setPollutant}>
            <SelectTrigger className="w-56">
              <SelectValue placeholder="Select Pollutant" />
            </SelectTrigger>
            <SelectContent>
              <SelectItem value="PM2.5 (µg/m³)">PM2.5 (µg/m³)</SelectItem>
              <SelectItem value="PM10 (µg/m³)">PM10 (µg/m³)</SelectItem>
              <SelectItem value="NO2 (µg/m³)">NO2 (µg/m³)</SelectItem>
              <SelectItem value="CO (mg/m³)">CO (mg/m³)</SelectItem>
              <SelectItem value="Ozone (µg/m³)">Ozone (µg/m³)</SelectItem>
            </SelectContent>
          </Select>
          <Input
            type="date"
            value={startDate}
            onChange={(e) => setStartDate(e.target.value)}
          />
          <Input
            type="date"
            value={endDate}
            onChange={(e) => setEndDate(e.target.value)}
          />
        </CardContent>
      </Card>

      {/* Pollutant Levels Over Time */}
      <Card>
        <CardHeader>
          <CardTitle>{pollutant} Levels Over Time</CardTitle>
        </CardHeader>
        <CardContent>
          <ResponsiveContainer width="100%" height={300}>
            <LineChart data={data}>
              <CartesianGrid strokeDasharray="3 3" />
              <XAxis dataKey="Timestamp" />
              <YAxis />
              <Tooltip />
              <Line type="monotone" dataKey="pollutant" stroke="#007bff" />
            </LineChart>
          </ResponsiveContainer>
        </CardContent>
      </Card>

      {/* Predicted AQI Over Time */}
      <Card>
        <CardHeader>
          <CardTitle>Predicted AQI Over Time</CardTitle>
        </CardHeader>
        <CardContent>
          <ResponsiveContainer width="100%" height={300}>
            <LineChart data={data}>
              <CartesianGrid strokeDasharray="3 3" />
              <XAxis dataKey="Timestamp" />
              <YAxis />
              <Tooltip />
              <Line type="monotone" dataKey="Predicted_AQI" stroke="#dc3545" />
            </LineChart>
          </ResponsiveContainer>
        </CardContent>
      </Card>

      {/* Data Table */}
      <Card>
        <CardHeader>
          <CardTitle>Data & Predictions</CardTitle>
        </CardHeader>
        <CardContent>
          <table className="w-full border text-sm">
            <thead>
              <tr className="bg-slate-100">
                <th className="p-2 border">Timestamp</th>
                <th className="p-2 border">{pollutant}</th>
                <th className="p-2 border">Predicted AQI</th>
                <th className="p-2 border">AQI Level</th>
              </tr>
            </thead>
            <tbody>
              {data.map((row, i) => (
                <tr key={i}>
                  <td className="p-2 border">{row.Timestamp}</td>
                  <td className="p-2 border">{row.pollutant}</td>
                  <td className="p-2 border">{row.Predicted_AQI}</td>
                  <td className="p-2 border">{row.AQI_Level}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </CardContent>
      </Card>

      {/* Alerts */}
      <Card>
        <CardHeader>
          <CardTitle>🚨 Alerts</CardTitle>
        </CardHeader>
        <CardContent>
          {alerts.length > 0 ? (
            alerts.map((a, i) => (
              <div
                key={i}
                className="flex items-center gap-2 text-red-600 mb-2"
              >
                <AlertCircle className="h-4 w-4" />
                {a.Timestamp} - {a.AQI_Level} AQI ({a.Predicted_AQI})
              </div>
            ))
          ) : (
            <div className="flex items-center gap-2 text-green-600">
              <CheckCircle className="h-4 w-4" /> No severe alerts in this range ✅
            </div>
          )}
        </CardContent>
      </Card>
    </div>
  );
}
