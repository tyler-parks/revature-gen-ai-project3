import { useEffect, useRef, useState } from "react"
import { Button, Container, Form } from "react-bootstrap"
import { useNavigate } from "react-router-dom"
import { store } from "../GlobalData/store"

export const Login:React.FC = () => {

    const [inputUsername, setInputUsername] = useState<string>("")
    const [inputPassword, setInputPassword] = useState<string>("")

    //define my useNavigate hook so we can switch URLs programmatically 
    const navigate = useNavigate()

    //Use the useRef and useEffect hooks to "focus" our username input box on component load
    const usernameRef = useRef<HTMLInputElement>(null)

    useEffect(() => {
        usernameRef.current?.focus() //"focus" whatever the ref is pointing to, so the user can type right away
    }, [])

    //Function that sends a Login request
    const login = () => {
        if(inputUsername == "captain" && inputPassword == "qwer"){
            store.loggedInUser = {
                "id": 1,
                "username": "captain",
                "email": "captain@stardestroyer.net"
            }
            navigate("/dashboard")
        }else{
            alert("UNAUTHORIZED ENTRY DETECTED. INITIATING SELF DESTRUCT...")
        }
    }

    return(
        // Bootstrap gives us this Container element - it does some default padding/centering
        <Container>
            <h1>Planetary Navigation System Login</h1>

            <div>
                <Form.Control
                    type="text"
                    placeholder="username"
                    name="username"
                    ref={usernameRef}
                    value={inputUsername}
                    onChange={(event) => setInputUsername(event.target.value)}
                />
            </div>

            <div>
                <Form.Control
                    type="password"
                    placeholder="password"
                    name="password"
                    value={inputPassword}
                    onChange={(event) => setInputPassword(event.target.value)}
                />
            </div>

            <Button className="btn-success m-1" onClick={login}>Login</Button>
        </Container>
    )

}