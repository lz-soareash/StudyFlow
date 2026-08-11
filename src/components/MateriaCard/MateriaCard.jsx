import "./MateriaCard.css";
import { useNavigate } from "react-router-dom";


function MateriaCard({
    icone,
    nome,
    aulas,
    exercicios,
    progresso,
    link
}) {


    const navigate = useNavigate();


    return (

        <div className="materia-card">


            <div className="materia-header">


                <div className="materia-icon">

                    {icone}

                </div>


                <h2>
                    {nome}
                </h2>


            </div>



            <div className="materia-info">


                <p>
                    📚 {aulas} aulas
                </p>


                <p>
                    📝 {exercicios} exercícios
                </p>


            </div>



            <div className="progress-container">


                <div
                    className="progress"
                    style={{
                        width:`${progresso}%`
                    }}
                />


            </div>


            <p className="porcentagem">

                {progresso}% concluído

            </p>



            <button
                onClick={() => navigate(link)}
            >

                Continuar estudando

            </button>


        </div>

    );

}


export default MateriaCard;