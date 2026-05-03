#include "StormGreenAmpt.h"

#include "text.h"

StormGreenAmpt::StormGreenAmpt() :
    m_dt(-1), m_nCells(-1), m_tSnow(0.0f), m_t0(1.0f), m_infilFactor(1.0f), m_deepPercRate(1.2f),
    m_maxSoilLyrs(-1), m_nSoilLyrs(nullptr),
    m_soilDepth(nullptr), m_soilPor(nullptr),
    m_soilClay(nullptr), m_soilSand(nullptr), m_ks(nullptr),
    m_initSoilWtrStoRatio(nullptr), m_soilFC(nullptr),
    m_meanTmp(nullptr), m_netPcp(nullptr), m_sd(nullptr),
    m_snowMelt(nullptr), m_snowAccu(nullptr), m_surfRf(nullptr),
    m_capillarySuction(nullptr), m_accumuDepth(nullptr),
    m_soilWtrSto(nullptr), m_infil(nullptr), m_infilCapacitySurplus(nullptr),
    m_exsPcp(nullptr){

}

StormGreenAmpt::~StormGreenAmpt() {
    if (m_capillarySuction != nullptr) Release1DArray(m_capillarySuction);
    if (m_accumuDepth != nullptr) Release1DArray(m_accumuDepth);
    if (m_soilWtrSto != nullptr) Release2DArray(m_soilWtrSto);
    if (m_infil != nullptr) Release1DArray(m_infil);
    if (m_infilCapacitySurplus != nullptr) Release1DArray(m_infilCapacitySurplus);
    if (m_exsPcp != nullptr) Release1DArray(m_exsPcp);
}

void StormGreenAmpt:: InitialOutputs() {
    // Only check necessary variables
    CHECK_POSITIVE(M_SUR_MR[0], m_nCells);
    CHECK_POINTER(M_SUR_SGA[0], m_nSoilLyrs);
    CHECK_POINTER(M_SUR_SGA[0], m_initSoilWtrStoRatio);
    CHECK_POINTER(M_SUR_SGA[0], m_soilFC);

    if (nullptr == m_infil) {
        output_icell_min = 0;
        output_icell_max = 10000000;
        printInfilMinT = 39000;
        printInfilMaxT = 39090;
        counter = 0;
        CheckInputData();
        Initialize1DArray(m_nCells, m_infil, 0.f);
        Initialize1DArray(m_nCells, m_infilCapacitySurplus, 0.f);
        Initialize2DArray(m_nCells, m_maxSoilLyrs, m_soilWtrSto, 0.f);
        Initialize1DArray(m_nCells, m_exsPcp, 0.);

//#pragma omp parallel for
        for (int i = 0; i < m_nCells; i++) {
            for (int j = 0; j < CVT_INT(m_nSoilLyrs[i]); j++) {
                if (m_initSoilWtrStoRatio[i] < 0.f || m_initSoilWtrStoRatio[i] > 1.f ||
                    m_soilFC[i][j] < 0.f) {
                    continue;
                }
                // Modified: define MOIST_IN as relative saturation above field capacity
                // soilWtrSto = FC + MOIST_IN * (Porosity - FC)
                // MOIST_IN=0 -> at field capacity, MOIST_IN=1 -> saturated
                float availStorage = m_soilPor[i][j] - m_soilFC[i][j];
                if (availStorage < 0.f) availStorage = 0.f;
                m_soilWtrSto[i][j] = m_soilFC[i][j] + m_initSoilWtrStoRatio[i] * availStorage;
            }
        }
        // std::cout << "\n[DEBUG] StormGreenAmpt Initialization Check:" << std::endl;

        // debug
        /*int debug_count = 0;
        for (int i = 0; i < m_nCells && debug_count < 5; i++) {
            if (m_initSoilWtrStoRatio[i] <= 0.f) continue;
            debug_count++;
            std::cout << "  Cell ID: " << i << ", InitRatio: " << m_initSoilWtrStoRatio[i] << std::endl;
            for (int j = 0; j < CVT_INT(m_nSoilLyrs[i]); j++) {
                std::cout << "    Layer " << j << ": FC=" << m_soilFC[i][j]
                    << " -> Calc Storage=" << m_soilWtrSto[i][j] << std::endl;
            }
        }*/
        /*//debug
        double total_storage = 0.0;
        double total_fc = 0.0;
        long valid_cells = 0;
        for (int i = 0; i < m_nCells; i++) {
            for (int j = 0; j < CVT_INT(m_nSoilLyrs[i]); j++) {
                total_storage += m_soilWtrSto[i][j];
                total_fc += m_soilFC[i][j];
            }
            if (CVT_INT(m_nSoilLyrs[i]) > 0) valid_cells++;
        }*/

        /*if (total_fc > 0) {
            std::cout << "[DEBUG] Basin Statistics:" << std::endl;
            std::cout << "  Avg Init Storage: " << (total_storage / valid_cells) << " mm" << std::endl;
            std::cout << "  Basin Avg Saturation: " << (total_storage / total_fc) * 100.0 << "%" << std::endl;
        }
        else {
            std::cout << "[DEBUG] WARNING: Total Field Capacity is 0!" << std::endl;
        }*/
    }
}

void StormGreenAmpt::Get1DData(const char *key, int *n, float **data) {
    InitialOutputs();
    *n = m_nCells;
    string sk(key);
    if (StringMatch(sk, VAR_INFIL[0])) { //infiltration
        *data = m_infil;
    } else if (StringMatch(sk, VAR_INFILCAPSURPLUS[0])) {
        *data = m_infilCapacitySurplus;
    } else if (StringMatch(sk, VAR_ACC_INFIL[0])) {
        *data = m_accumuDepth;
    } else if (StringMatch(sk, VAR_EXCP[0])) {
        *data = m_exsPcp; // excess precipitation
    }
    else {
        throw ModelException(M_SUR_SGA[0], "Get1DData",
                             "Parameter " + sk + " does not exist.");
    }
}

void StormGreenAmpt::Get2DData(const char* key, int* nrows, int* ncols, float*** data) {
    InitialOutputs();
    string sk(key);
    *nrows = m_nCells;
    *ncols = m_maxSoilLyrs;

    if (StringMatch(sk, VAR_SOL_ST[0])) {
        *data = m_soilWtrSto;
    }
    else {
        throw ModelException(M_SUR_SGA[0], "Get2DData",
                             "Output " + sk + " does not exist.");
    }
}

bool StormGreenAmpt::CheckInputData() {
    CHECK_POSITIVE(M_SUR_SGA[0], m_dt);
    CHECK_POSITIVE(M_SUR_SGA[0], m_nCells);
    CHECK_POSITIVE(M_SUR_SGA[0], m_maxSoilLyrs);
    CHECK_POINTER(M_SUR_SGA[0], m_nSoilLyrs);
    CHECK_POINTER(M_SUR_SGA[0], m_soilDepth);
    CHECK_POINTER(M_SUR_SGA[0], m_soilPor);
    CHECK_POINTER(M_SUR_SGA[0], m_soilClay);
    CHECK_POINTER(M_SUR_SGA[0], m_soilSand);
    CHECK_POINTER(M_SUR_SGA[0], m_ks);
    CHECK_POINTER(M_SUR_SGA[0], m_initSoilWtrStoRatio);
    CHECK_POINTER(M_SUR_SGA[0], m_soilFC);
    CHECK_POINTER(M_SUR_SGA[0], m_meanTmp);
    CHECK_POINTER(M_SUR_SGA[0], m_netPcp);
    //CHECK_POINTER(M_SUR_SGA[0], m_deprSto);
    //CHECK_POINTER(M_SUR_SGA[0], m_surfRf);

    return true;
}

int StormGreenAmpt::Execute(void) {
    InitialOutputs();
    counter++;
    if (counter == 1) {
        FILE* f = fopen("/tmp/sga_infilfactor.txt", "w");
        if (f) {
            fprintf(f, "m_infilFactor = %.4f\n", m_infilFactor);
            fclose(f);
        }
    }
# ifdef _DEBUG
    //string baseOutputPath = "G:\\program\\\seims\\\data\\log\\";
    std::ostringstream infiltOss;
    infiltOss << m_outpath << "infilt_" << counter << ".txt";
    string infiltFile = infiltOss.str();

    //if (counter == 0 && _access(infiltFile.c_str(), 0) == 0) {
    //	if (remove(infiltFile.c_str()) == 0) {
    //		cout << "succeed to delete infiltration  file.  " << endl;
    //	}
    //	else {
    //		cout << "failed to delete infiltration file.  " << endl;
    //	}
    //}
    if ((counter >= printInfilMinT && counter <= printInfilMaxT) && !infiltFileFptr.is_open()) {
        if (DeleteExistedFile(infiltFile) == 0) {
            cout << "Deleted " << infiltFile << endl;
        }
        infiltFileFptr.open(infiltFile.c_str(), std::ios::out | std::ios::app);
        infiltFileFptr << "timestamp " << counter << endl;
    }
#endif

    // allocate intermediate variables
    if (nullptr == m_capillarySuction) {
        Initialize1DArray(m_nCells, m_capillarySuction, 0.f);
        Initialize1DArray(m_nCells, m_accumuDepth, 0.f);

//#pragma omp parallel for
        for (int i = 0; i < m_nCells; ++i) {
            if (m_nSoilLyrs[i] > 0) {
                m_capillarySuction[i] = CalculateCapillarySuction(m_soilPor[i][0],
                                                                  m_soilClay[i][0],
                                                                  m_soilSand[i][0]);
            }
        }
    }

//#pragma omp parallel for
    for (int i = 0; i < m_nCells; i++) {
        // only calculate the first soillayer
        int j = 0;

        float snowMelt = 0.f;
        float snowAcc = 0.f;
        if (m_snowMelt != nullptr) {
            snowMelt = m_snowMelt[i];
        }
        if (m_snowAccu != nullptr) {
            snowAcc = m_snowAccu[i];
        }

        float hWater = m_netPcp[i];
        //account for the effects of snow melt and soil temperature
        if (m_meanTmp[i] <= m_tSnow) {
            // snow, without snow melt
            hWater = 0.0f;
        }
        else if (m_meanTmp[i] > m_tSnow && m_meanTmp[i] <= m_t0 && snowAcc > hWater) {
            // rain on snow, no snow melt, but rainfall is still liquid water
            hWater = m_netPcp[i] + m_sd[i];
        }
        else {
            //the old depression water has been added.(m_deprSto)
            hWater = m_netPcp[i] + m_sd[i] + snowMelt;
        }

        //hWater += m_surfRf[i];

        // effective matric potential (m)
        float matricPotential = (m_soilPor[i][j] - m_soilWtrSto[i][j]) * m_capillarySuction[i] / 1000.f;
        // algorithm of Li, 1996, uesd in C2SC2D
        float ks = m_ks[i][j] / 1000.f / 3600.f; // mm/h -> m/s
        float dt = m_dt;
        float infilDepth = m_accumuDepth[i] / 1000.f; // mm ->m

        float p1 = ks * dt - 2.f * infilDepth;
        float p2 = ks * (infilDepth + matricPotential);
        // infiltration rate (m/s)
        float infilRate = (p1 + CalSqrt(CalPow(p1, 2.f) + 8.f * p2 * dt)) / (2.f * dt);

        //float infilCap = (m_soilPor[i][j] - m_soilWtrSto[i][j]) * m_soilDepth[i][j];
        float infilCap = 0.f;
        for (int k = 0; k < CVT_INT(m_nSoilLyrs[i]); k++) {
            float deficit = m_soilPor[i][k] - m_soilWtrSto[i][k];
            if (deficit > 0.f) {
                infilCap += deficit * m_soilDepth[i][k];
            }
        }

        if (hWater > 0) {
            // for frozen soil
            //if (m_soilTemp[i] <= m_tSoilFrozen && m_soilMoisture[i] >= m_sFrozen*m_porosity[i])
            //{
            //	m_pe[i] = pNet;
            //	m_infil[i] = 0.0f;
            //}
            //for saturation overland flow
            if (m_soilWtrSto[i][j] > m_soilPor[i][j]) {
                m_infil[i] = 0.0f;
                m_infilCapacitySurplus[i] = 0.f;
            }
            else {
                float rawInfil = Min(infilRate * dt * 1000.f, infilCap); // mm
                // Apply infiltration reduction factor to increase surface runoff
                rawInfil *= m_infilFactor;

                // Limit infiltration to available water, but INFIL_FACTOR now works
                // even when infilRate*dt > hWater
                m_infil[i] = Min(hWater, rawInfil);
                m_infilCapacitySurplus[i] = (rawInfil > hWater) ? (rawInfil - hWater) : 0.f;

                //Compute the cumulative depth of infiltration
                m_accumuDepth[i] += m_infil[i];


                if (m_soilDepth != nullptr) {
                    //m_soilWtrSto[i][j] += m_infil[i] / m_soilDepth[i][j];
                    if (m_infil[i] > 0.f) {
                        float remainInfil = m_infil[i]; // mm
                        for (int k = 0; k < CVT_INT(m_nSoilLyrs[i]); k++) {
                            float deficit = (m_soilPor[i][k] - m_soilWtrSto[i][k]) * m_soilDepth[i][k]; // mm
                            if (deficit <= 0.f) continue;
                            float fill = Min(remainInfil, deficit);
                            m_soilWtrSto[i][k] += fill / m_soilDepth[i][k];
                            remainInfil -= fill;
                            if (remainInfil <= 0.f) break;
                        }
                    }
                    // Deep percolation: water lost from bottom soil layer to deep groundwater
                    // Scaled by saturation ratio to ensure percolation occurs even before FC
                    {
                        if (m_nSoilLyrs != nullptr && m_nSoilLyrs[i] > 0 && m_nSoilLyrs[i] <= m_maxSoilLyrs) {
                            int lastLayer = CVT_INT(m_nSoilLyrs[i]) - 1;
                            if (lastLayer >= 0 && m_soilPor != nullptr && m_soilPor[i] != nullptr &&
                                m_soilWtrSto != nullptr && m_soilWtrSto[i] != nullptr &&
                                m_soilDepth != nullptr && m_soilDepth[i] != nullptr &&
                                m_soilPor[i][lastLayer] > 0.001f && m_soilDepth[i][lastLayer] > 0.001f) {
                                float satRatio = m_soilWtrSto[i][lastLayer] / m_soilPor[i][lastLayer];
                                if (satRatio > 0.01f) {
                                    float deepPerc = m_deepPercRate * satRatio * m_dt / 3600.f;
                                    float maxLoss = m_soilWtrSto[i][lastLayer] * m_soilDepth[i][lastLayer];
                                    deepPerc = Min(deepPerc, maxLoss);
                                    m_soilWtrSto[i][lastLayer] -= deepPerc / m_soilDepth[i][lastLayer];
                                }
                            }
                        }
                    }
                }
            }
            m_exsPcp[i] = hWater - m_infil[i];
            // xdw modify
            //m_surfRf[i] = hWater - m_infil[i];  // sr is temporarily used to stored the water depth including the depression storage
        } else {
            //m_surfRf[i] = 0.0f;
            m_infil[i] = 0.0f;
            m_infilCapacitySurplus[i] = Min(infilRate * dt * 1000.f, infilCap);

            m_exsPcp[i] = 0.f;
        }

        // debug: print summary for first timestep and occasional storm timesteps
        /*
        if ((counter <= 2 && i < 5) || (counter >= 980 && counter <= 990 && i == 1304)) {
            std::cout << "[DEBUG-SGA] date=" << m_year << "-" << m_month << "-" << m_day
                      << " cell=" << i << " step=" << counter
                      << " hWater=" << hWater << "mm"
                      << " ks=" << (ks*1000*3600) << "mm/h"
                      << " matPot=" << matricPotential << "m"
                      << " infilRate=" << (infilRate*1000*3600) << "mm/h"
                      << " infil=" << m_infil[i] << "mm"
                      << " exsPcp=" << m_exsPcp[i] << "mm"
                      << " accum=" << m_accumuDepth[i] << "mm"
                      << " por=" << m_soilPor[i][j]
                      << " moist=" << m_soilWtrSto[i][j]
                      << " suction=" << m_capillarySuction[i]
                      << std::endl;
            std::cout.flush();
        }
        */
        // --- DEBUG PRINT ---
        std::vector<int> targetCells = { 1304, 1193, 1192, 1191, 1190,
                                     1189, 1188, 1187, 1186, 1185,
                                     1294, 1404, 1403, 1513, 1623,
                                     1622, 1731, 1730, 1838, 1837, 1836,
                                     1944 };
        bool isDebugTarget = false;
        for (int id : targetCells) { if (i == id) { isDebugTarget = true; break; } }

        if (false) { // TRACE_CSV disabled
            std::cout << "[TRACE_CSV],Step," << counter  
                << ",Module,GreenAmpt"
                << ",Cell," << i
                << ",NetRain," << m_netPcp[i]
                << ",Infiltration," << m_infil[i]
                << ",Excess_Pcp," << m_exsPcp[i]
                << ",Sat_Deficit," << (m_soilPor[i][0] - m_soilWtrSto[i][0])
                << std::endl;
        }

# ifdef IS_DEBUG
        if ((counter >= printInfilMinT && counter <= printInfilMaxT)) {
            if (i >= output_icell_min && i <= output_icell_max && infiltFileFptr.is_open()) {
                infiltFileFptr << "icell: " << i << " infil: " << m_infil[i] << " acc: " << m_accumuDepth[i] << " pNet: " << m_netPcp[i] << " m_sr: " << m_surfRf[i] << endl;
            }
        }
# endif
    }
    infiltFileFptr.close();
    
    // Diagnostic: sum exsPcp and infil over all cells
    static FILE* diagf = nullptr;
    if (diagf == nullptr) diagf = fopen("/tmp/sga_diag.csv", "w");
    double sum_exs = 0, sum_inf = 0, sum_pnet = 0;
    for (int i = 0; i < m_nCells; i++) {
        sum_exs += m_exsPcp[i];
        sum_inf += m_infil[i];
        sum_pnet += m_netPcp[i];
    }
    fprintf(diagf, "%d,%.4f,%.4f,%.4f\n", counter, sum_pnet, sum_inf, sum_exs);
    fflush(diagf);
    
    return 0;
}

//this function calculated the wetting front matric potential (mm)
float StormGreenAmpt::CalculateCapillarySuction(float por, float clay, float sand) {
    float cs = 10.0f * CalExp(6.5309f - 7.32561f * por + 0.001583f * CalPow(clay, 2) + 3.809479f * CalPow(por, 2)
                              + 0.000344f * sand * clay - 0.049837f * por * sand
                              + 0.001608f * CalPow(por, 2) * CalPow(sand, 2)
                              + 0.001602f * CalPow(por, 2) * CalPow(clay, 2) - 0.0000136f * CalPow(sand, 2) * clay -
                              0.003479f * CalPow(clay, 2) * por - 0.000799f * CalPow(sand, 2) * por);
    // debug
    /*if (cs < 0.00001f) {
        std::cout << "\n[ERROR] Capillary Suction Underflow Detected!" << std::endl;
        std::cout << "  -> Inputs: Por=" << por << ", Clay=" << clay << ", Sand=" << sand << std::endl;
        std::cout << "  -> Result CS: " << cs << " (Should not be 0)" << std::endl;
        std::cout << "  -> Hint: Check if Clay/Sand are Percent(0-100) or Fraction(0-1). Formula usually expects Percent." << std::endl;
    }*/
    return cs;
}


void StormGreenAmpt::SetValue(const char *key, const int value) {
    string sk(key);
    if (m_stormMode && StringMatch(sk, Tag_HillSlopeTimeStep[0])) {
        m_dt = value;
    } else {
        throw ModelException(M_SUR_SGA[0], "SetValue",
                             "Parameter " + sk + " does not exist.");
    }

}

void StormGreenAmpt::SetValue(const char *key, const FLTPT value) {
    string sk(key);
    if (StringMatch(sk, "INFIL_FACTOR")) {
        m_infilFactor = (float)value;
    } else if (StringMatch(sk, "DEEP_PERC_RATE")) {
        m_deepPercRate = (float)value;
    } else {
        throw ModelException(M_SUR_SGA[0], "SetValue",
                             "Parameter " + sk + " does not exist.");
    }
}

void StormGreenAmpt::Set1DData(const char *key, const int n, FLTPT *data) {
    CheckInputSize(M_SUR_SGA[0], key, n, m_nCells);
    string sk(key);
    if (StringMatch(sk, VAR_TMEAN[0])) {
        m_meanTmp = data;
    } else if (StringMatch(sk, VAR_NEPR[0])) {
        m_netPcp = data;
    } else if (StringMatch(sk, VAR_DPST[0])) {
        m_sd = data;
    } else if (StringMatch(sk, VAR_SURU[0])) {
        m_surfRf = data;
    } else if (StringMatch(sk, VAR_SNME[0])) {
        m_snowMelt = data;
    } else if (StringMatch(sk, VAR_MOIST_IN[0])) {
        m_initSoilWtrStoRatio = data;
    } else {
        throw ModelException(M_SUR_SGA[0], "Set1DData",
                             "Parameter " + sk + " does not exist.");
    }
}

void StormGreenAmpt::Set1DData(const char* key, const int n, int* data) {
    CheckInputSize(M_SUR_SGA[0], key, n, m_nCells);
    string sk(key);
    if (StringMatch(sk, VAR_SOILLAYERS[0])) {
        m_nSoilLyrs = data;
    }
    else {
        throw ModelException(M_SUR_SGA[0], "Set1DData",
            "Parameter " + sk + " does not exist.");
    }
}

void StormGreenAmpt::Set2DData(const char* key, int nrows, int ncols, float** data) {
    string sk(key);
    CheckInputSize2D(M_SUR_SGA[0], key, nrows, ncols, m_nCells, m_maxSoilLyrs);
    if (StringMatch(sk, VAR_CONDUCT[0])) {
        m_ks = data;
    } else if (StringMatch(sk, VAR_CLAY[0])) {
        m_soilClay = data;
    } else if (StringMatch(sk, VAR_SAND[0])) {
        m_soilSand = data;
    } else if (StringMatch(sk, VAR_FIELDCAP[0])) {
        m_soilFC = data;
    } else if (StringMatch(sk, VAR_POROST[0])) {
        m_soilPor = data;
    } else if (StringMatch(sk, VAR_SOILDEPTH[0])) {
        m_soilDepth = data;
    } else {
        throw ModelException(M_SUR_SGA[0], "Set2DData",
                             "Parameter " + sk + " does not exist.");
    }
}
