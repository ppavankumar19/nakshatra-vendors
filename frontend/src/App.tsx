import { Routes, Route } from "react-router-dom";
import Layout from "./components/Layout";
import Home from "./pages/Home";
import Category from "./pages/Category";
import Search from "./pages/Search";
import Scraper from "./pages/Scraper";

export default function App() {
  return (
    <Routes>
      <Route element={<Layout />}>
        <Route path="/" element={<Home />} />
        <Route path="/categories/:slug" element={<Category />} />
        <Route path="/search" element={<Search />} />
        <Route path="/scraper" element={<Scraper />} />
      </Route>
    </Routes>
  );
}
