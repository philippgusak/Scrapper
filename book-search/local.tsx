import { createRoot } from "react-dom/client";
import BookExplorer from "./app/book-explorer";
import "./app/globals.css";

createRoot(document.getElementById("root")!).render(<BookExplorer />);
