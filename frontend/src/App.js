import React from "react";
import "@/App.css";
import { BrowserRouter, Routes, Route } from "react-router-dom";
import SiteHeader from "./components/SiteHeader";
import Home from "./pages/Home";
import SyllabusExplorer from "./pages/SyllabusExplorer";

function App() {
  return (
    <div className="App">
      <BrowserRouter>
        <SiteHeader />
        <Routes>
          <Route path="/" element={<Home />} />
          <Route path="/syllabus" element={<SyllabusExplorer />} />
        </Routes>
      </BrowserRouter>
    </div>
  );
}

export default App;
