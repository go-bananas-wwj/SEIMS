#include <iostream>
#include "db_mongoc.h"
#include "data_raster.hpp"

using namespace ccgl::db_mongoc;
using namespace ccgl::data_raster;

int main() {
    mongoc_init();
    MongoClient* client = MongoClient::Init("127.0.0.1", 27017);
    if (!client) { std::cout << "client null\n"; return 1; }
    
    MongoGridFs* gfs = new MongoGridFs(client->GetGridFs("demo_AndrewsForest30m_model", "SPATIAL"));
    if (!gfs) { std::cout << "gfs null\n"; return 1; }
    
    std::cout << "Before IntRaster::Init\n" << std::flush;
    IntRaster* rs = IntRaster::Init(gfs, "0_SUBBASIN", true, nullptr, true, -9999);
    std::cout << "After IntRaster::Init\n" << std::flush;
    
    if (rs) {
        std::cout << "rows=" << rs->GetRows() << " cols=" << rs->GetCols() << " cells=" << rs->GetCellNumber() << "\n";
        delete rs;
    } else {
        std::cout << "rs is null\n";
    }
    
    delete gfs;
    client->Destroy();
    delete client;
    mongoc_cleanup();
    return 0;
}
