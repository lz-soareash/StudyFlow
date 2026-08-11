import "./StatCard.css";


function StatCard({icone, titulo, valor, descricao}){


    return(

        <div className="stat-card">


            <div className="stat-icon">

                {icone}

            </div>


            <div>

                <h3>
                    {titulo}
                </h3>


                <h2>
                    {valor}
                </h2>


                <p>
                    {descricao}
                </p>

            </div>


        </div>

    );

}


export default StatCard;    