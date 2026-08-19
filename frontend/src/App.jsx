import { BrowserRouter, Routes, Route } from "react-router-dom";

import Home from "./pages/Home";
import History from "./pages/History";
import Settings from "./pages/Settings";
import Memory from "./pages/Memory";


function App() {
  return (
    <BrowserRouter>

      <Routes>

        {/* Default */}
        <Route
          path="/"
          element={<Home />}
        />

        {/* New Chat */}
        <Route
          path="/chat"
          element={<Home />}
        />

        {/* Existing Conversation */}
        <Route
          path="/chat/:conversationId"
          element={<Home />}
        />

        {/* History */}
        <Route
          path="/history"
          element={<History />}
        />

        {/* Settings */}
        <Route
          path="/settings"
          element={<Settings />}
        />

        {/* Memory */}
        <Route
          path="/memory"
          element={<Memory />}
        />

      </Routes>

    </BrowserRouter>
  );
}


export default App;