import axios from "axios"
import { Button, Card, Form } from "react-bootstrap"
import { useState } from "react"
import 'bootstrap-icons/font/bootstrap-icons.css'

export const Chat:React.FC = () => {

    const [input, setInput] = useState<string>("")
    const [prevInput, setPrevInput] = useState<string>("")
    const [response, setResponse] = useState<string>("")
    const [loading, setLoading] = useState<boolean>(false)

    const sendMessage = async () => {
        setLoading(true)

        const chatResponse = await axios.post("http://127.0.0.1:8000/chat/", {input:input})
        //const response = await axios.post("http://127.0.0.1:8000/chat/memory-chat", {input:input})
        
        setResponse(chatResponse.data.content)
        setPrevInput(input)
        setInput("")
        setLoading(false)
    }
    
    return(
        <Card>
            <h4>First Mate Chat</h4>
            <div className="d-flex gap-2">
                <Form.Control 
                    type="text"
                    placeholder="Send a message to the First Mate here..."
                    value={input}
                    onChange={(event) => setInput(event.target.value)}
                />
                <Button onClick={sendMessage} disabled={loading}>
                    {loading ? 
                        <i className="bi bi-arrow-repeat"></i> : <i className="bi bi-send-fill"></i>
                    }
                </Button>
                
            </div>
            {prevInput && <p className="mt-3 text-start"><b>Captain: </b>{prevInput}</p>}
            {response && <p className="text-start"><b>First Mate: </b>{response}</p>}
        </Card>
    )
}