import { useEffect, useState } from "react";
import Login from "./Login";
import Signup from "./Signup";


function App() {
  const [user, setUser] = useState(null);

  useEffect(() => {
    const token = localStorage.getItem("token");

    if (token) {
      fetch("http://127.0.0.1:5000/api/auth/verify", {
        headers: {
          Authorization: `Bearer ${token}`,
        },
      })
        .then(res => res.json())
        .then(data => setUser(data.logged_in_as));
    }
  }, []);

  return (
    <div style={{ padding: "20px" }}>
      

      {user ? (
        <p>Logged in as: {user}</p>
      ) : (
        <>
          <Signup />
          <Login />
        </>
      )}
    </div>
  );
}

export default App;
