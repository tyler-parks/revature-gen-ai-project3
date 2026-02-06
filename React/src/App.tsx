import { BrowserRouter, Route, Routes } from 'react-router-dom'
import { Dashboard } from './Components/Dashboard'
import { Login } from './Components/Login'

import './App.css'
import 'bootstrap/dist/css/bootstrap.css'

function App() {

  return (
    <>
      <BrowserRouter>
        <Routes>
          <Route path="/" element={<Login/>}></Route>
          <Route path="/dashboard" element={<Dashboard/>}></Route>
        </Routes>
      </BrowserRouter>
    </>
  )
}

export default App
