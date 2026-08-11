import "./Questao.css";


function Questao({
    pergunta,
    alternativas,
    responder
}) {


    return (

        <div className="questao">

            <h2>
                {pergunta}
            </h2>


            {
                alternativas.map((alternativa)=>(

                    <button
                        key={alternativa.letra}
                        onClick={() => responder(alternativa.letra)}
                    >

                        {alternativa.letra}) {alternativa.texto}

                    </button>

                ))
            }


        </div>

    );

}


export default Questao;