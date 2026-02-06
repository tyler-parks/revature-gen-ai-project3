import axios from "axios"
import { useEffect, useState } from "react"
import { Button } from "react-bootstrap"
import { DataDisplay } from "./DataDisplay";
import { Chat } from "./Chat";
import { store } from "../GlobalData/store";

type Pokemon ={
    name: string;
    sprites: {
        front_default: string
    }
}

export const Dashboard:React.FC = () => {

    const [pokemon, setPokemon] = useState<Pokemon>()
    const [planets, setPlanets] = useState<any>([])

    useEffect(() => {
        getRandomPokemon()
        getAllPlanets()
    }, [])

    const getRandomPokemon = async () => {
        const numOfPokemon = 1025
        const randomNum = Math.floor(Math.random() * numOfPokemon) + 1
        const randomPokemon = await axios.get("https://pokeapi.co/api/v2/pokemon/" + randomNum)
        setPokemon(randomPokemon.data)
        //console.log(randomPokemon.data)
    }

    const getAllPlanets = async () => {
        const planets = await axios.get("http://127.0.0.1:8000/sql/")
        //console.log(planets.data)
        setPlanets(planets.data)
    }

    const createTestPlanet = async () => {
        const jsonPayload = {
            "name": "Test Planet",
            "description": "Test",
            "distance_from_sun_in_gigameters": 999,
            "diameter_in_gigameters": 999,
            "mass_relative_to_earth": 999,
            "moons": 999,
            "collectable_data": 999
        }

        const response = await axios.post("http://127.0.0.1:8000/sql/", jsonPayload)
        getAllPlanets();

        console.log(response)
    }

    const deleteTestPlanet = async () => {
        const response = await axios.delete("http://127.0.0.1:8000/sql/?planet_name=Test%20Planet")
        getAllPlanets();

        console.log(response)
    }

    return(
        <>
            <Button onClick={getRandomPokemon}>Get Pokemon</Button>
            <h3>Hello, {store.loggedInUser.username}. Your Pokemon is: {pokemon?.name}</h3>
            <img src={pokemon?.sprites.front_default} alt="pokemon"/>

            <hr/>

            <div>   
                <Chat/>
            </div>

            <hr/>

            <div>   
                <Button className="m-5 btn-warning" onClick={createTestPlanet}>Create Test Planet</Button>
                <Button className="m-5 btn-danger" onClick={deleteTestPlanet}>Delete Test Planet</Button>
            </div>

            <DataDisplay 
                title="Planets"
                columns={[
                    "id", 
                    "name", 
                    "description", 
                    "distance_from_sun_in_gigameters",
                    "diameter_in_gigameters",
                    "mass_relative_to_earth",
                    "moons",
                    "collectable_data"
                ]}
                data={planets}/>
        </>
    )
}