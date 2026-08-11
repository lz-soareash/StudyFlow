import "./Modulo.css";


function Modulo({

    titulo,
    aulas

}){


    return (

        <div className="modulo">


            <h2>
                {titulo}
            </h2>



            <div className="aulas">


                {
                    aulas.map((aula,index)=>(


                        <div
                            className="aula"
                            key={index}
                        >


                            <span>

                                {aula.concluida ? "✓" : "🔒"}

                            </span>



                            <p>

                                {aula.nome}

                            </p>



                        </div>


                    ))
                }


            </div>


        </div>

    );


}


export default Modulo;