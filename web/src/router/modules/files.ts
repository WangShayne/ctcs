const Layout = () => import("@/layout/index.vue");

export default {
  path: "/files",
  name: "FileManagement",
  component: Layout,
  redirect: "/files/index",
  meta: {
    icon: "ep/document",
    title: "文件管理",
    rank: 12
  },
  children: [
    {
      path: "/files/index",
      name: "FileManagementPage",
      component: () => import("@/views/platform/files/index.vue"),
      meta: {
        title: "文件管理"
      }
    }
  ]
} satisfies RouteConfigsTable;
