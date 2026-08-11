import "./Trilha.css";


function Trilha({

    titulo,
    aulas

}){


    return (

        <div className="trilha">


            <h2>
                {titulo}
            </h2>



            <div className="trilha-aulas">


                {
                    aulas.map((aula,index)=>(


                        <div

                            className={
                                aula.atual
                                ?
                                "aula-item atual"
                                :
                                aula.concluida
                                ?
                                "aula-item concluida"
                                :
                                "aula-item bloqueada"
                            }

                            key={index}

                        >


                            <div className="aula-status">


                                {
                                    aula.concluida
                                    ?
                                    "✓"
                                    :
                                    aula.atual
                                    ?
                                    "▶"
                                    :
                                    "🔒"
                                }


                            </div>



                            <div>


                                <h3>

                                    {aula.nome}

                                </h3>


                                <p>

                                    {aula.descricao}

                                </p>


                            </div>



                        </div>


                    ))
                }


            </div>


        </div>

    );

}


export default Trilha;