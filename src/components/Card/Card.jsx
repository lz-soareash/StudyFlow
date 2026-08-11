import "./Card.css";
import { useNavigate } from "react-router-dom";


function Card({titulo, progresso, descricao, link}){


    const navigate = useNavigate();


    return(

        <div className="card">


            <h2>
                {titulo}
            </h2>


            <p>
                {descricao}
            </p>


            <div className="progress-container">

                <div
                    className="progress"
                    style={{
                        width:`${progresso}%`
                    }}
                >

                </div>

            </div>


            <p>
                {progresso}% concluído
            </p>


            <button
    onClick={() => link && navigate(link)}
>
    Continuar estudando
</button>

           


        </div>

    );

}


export default Card;