import Sidebar from "../Sidebar/Sidebar";
import Navbar from "../Navbar/Navbar";

import "./Layout.css";


function Layout({children}){

    return(

        <div className="layout">


            <Sidebar/>


            <main className="content">


                <Navbar/>


                <section className="page">

                    {children}

                </section>


            </main>


        </div>

    );

}


export default Layout;