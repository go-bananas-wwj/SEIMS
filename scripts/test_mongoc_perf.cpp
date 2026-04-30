#include <mongoc/mongoc.h>
#include <stdio.h>
#include <chrono>

int main() {
    mongoc_init();
    mongoc_client_t* client = mongoc_client_new("mongodb://127.0.0.1:27017");
    mongoc_collection_t* coll = mongoc_client_get_collection(client, "demo_AndrewsForest30m_HydroClimate", "DATA_VALUES");

    bson_t* filter = BCON_NEW(
        "TYPE", BCON_UTF8("TMEAN"),
        "TIMESTEP", BCON_INT32(300),
        "STATIONID", "{", "$in", "[", BCON_INT32(101), BCON_INT32(102), BCON_INT32(103), BCON_INT32(104), BCON_INT32(105), BCON_INT32(106), BCON_INT32(107), BCON_INT32(108), "]", "}",
        "UTCDATETIME", "{", "$gte", BCON_DATE_TIME(1423119600000LL), "$lte", BCON_DATE_TIME(1423425600000LL), "}"
    );
    bson_t* opts = BCON_NEW("sort", "{", "STATIONID", BCON_INT32(1), "UTCDATETIME", BCON_INT32(1), "}");

    auto t0 = std::chrono::steady_clock::now();
    mongoc_cursor_t* cursor = mongoc_collection_find_with_opts(coll, filter, opts, NULL);
    auto t1 = std::chrono::steady_clock::now();

    const bson_t* doc;
    int count = 0;
    auto t2 = std::chrono::steady_clock::now();
    while (mongoc_cursor_next(cursor, &doc)) {
        bson_iter_t iter;
        int sid = 0;
        double val = 0;
        if (bson_iter_init_find(&iter, doc, "STATIONID")) {
            sid = bson_iter_int32(&iter);
        }
        if (bson_iter_init_find(&iter, doc, "VALUE")) {
            val = bson_iter_double(&iter);
        }
        count++;
        if (count <= 3) {
            printf("doc %d: sid=%d val=%.2f\n", count, sid, val);
        }
    }
    auto t3 = std::chrono::steady_clock::now();

    bson_error_t err;
    if (mongoc_cursor_error(cursor, &err)) {
        printf("cursor error: %s\n", err.message);
    }

    printf("ExecuteQuery: %ld ms\n", std::chrono::duration_cast<std::chrono::milliseconds>(t1 - t0).count());
    printf("Loop: %ld ms count=%d\n", std::chrono::duration_cast<std::chrono::milliseconds>(t3 - t2).count(), count);

    mongoc_cursor_destroy(cursor);
    bson_destroy(filter);
    bson_destroy(opts);
    mongoc_collection_destroy(coll);
    mongoc_client_destroy(client);
    mongoc_cleanup();
    return 0;
}
