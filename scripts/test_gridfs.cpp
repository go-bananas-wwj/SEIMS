#include <mongoc/mongoc.h>
#include <stdio.h>

int main() {
    mongoc_init();
    mongoc_client_t* client = mongoc_client_new("mongodb://127.0.0.1:27017");
    mongoc_gridfs_t* gfs = mongoc_client_get_gridfs(client, "demo_AndrewsForest30m_model", "SPATIAL", NULL);
    if (!gfs) { printf("GFS failed\n"); return 1; }

    bson_t filter = BSON_INITIALIZER;
    BSON_APPEND_UTF8(&filter, "filename", "0_SUBBASIN");
    bson_error_t err;
    mongoc_gridfs_file_t* gfile = mongoc_gridfs_find_one_with_opts(gfs, &filter, NULL, &err);
    if (!gfile) { printf("File not found: %s\n", err.message); return 1; }

    printf("File found, length=%ld\n", (long)mongoc_gridfs_file_get_length(gfile));
    const bson_t* meta = mongoc_gridfs_file_get_metadata(gfile);
    if (!meta) {
        printf("metadata is NULL\n");
    } else {
        char* s = bson_as_json(meta, NULL);
        printf("metadata: %s\n", s);
        bson_free(s);
        bson_t* copy = bson_copy(meta);
        bson_iter_t iter;
        if (bson_iter_init(&iter, copy)) {
            printf("bson_iter_init OK\n");
        }
        bson_destroy(copy);
    }
    mongoc_gridfs_file_destroy(gfile);
    mongoc_gridfs_destroy(gfs);
    mongoc_client_destroy(client);
    mongoc_cleanup();
    return 0;
}
